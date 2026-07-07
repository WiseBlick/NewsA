import logging
import json
from datetime import date
from pathlib import Path
from typing import Any
from dataclasses import asdict

import config
from models import NewsArticle


class CacheService:
    """
    Service class for managing cached data.

    Provides methods to load, save, and clear cached information 
    stored in JSON files. Ensures that repeated API requests or 
    computations can be avoided by reusing previously saved results. 
    Useful for improving performance and reducing redundant calls.
    """

    def __init__(self):
        self.daily_stats: dict[str, Any] = {}

    def reset_cache(self) -> bool:
        """Delete cached file if it exists"""
        if config.CACHE_FILE_NAME.exists():
            config.CACHE_FILE_NAME.unlink()
            return True
        else:
            return False 

    def save_news(
            self, new_news: dict[str, Any], filename: str | None = None
    ) -> None:
        """
        Save new NewsAPI articles into cache file, merging with existing data.
        """

        path: str | Path = filename or config.CACHE_FILE_NAME
        news_from_cache: dict[str, Any] = self.get_data_from_cache()
        all_news: dict[str, Any] = self.build_news_dict(news_from_cache, new_news)

        self.save_to_json_file(
            path, all_news, 
            "News is save in cache",
            "Error: Failed to save news in cache"
        )

    def export_to_json(self, news: list[NewsArticle], filename: str | None = None
    ) -> None:
        """
        Export news data into a JSON file, using default or custom filename.
        """
        articles_dict = [asdict(article) for article in news]
        path = filename or config.JSON_EXPORT_FILE_NAME

        self.save_to_json_file(
            path, articles_dict, 
            "News is save in file",
            "Error: Failed to save news in file"
        )

    def save_to_json_file(
            self,
            path: str | Path,
            data: dict[str, Any] | list[NewsArticle],
            message_log_success: str,
            message_log_error: str
        ) -> bool:
        """
        Save data into a JSON file, ensuring directory exists 
        and logging success or failure.
        """

        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logging.info(f"{message_log_success}")
            return True
        except Exception as e:
            logging.warning(f"{message_log_error}: {e}")
            return False
    
    def get_data_from_cache(
            self, filename: str | None = None
            ) -> dict[str, Any]:
        """
        Load and return cached data from JSON file, 
        or empty dict if file is missing or invalid.
        """

        path = filename or config.CACHE_FILE_NAME
        if not Path(path).exists():
            return {}

        with open(path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return {}
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                return {}

    def build_news_dict(
            self, all_news: dict[str, Any], news: dict[str, Any]
    ) -> dict[str, Any]:
        """Merge API response data into the cumulative news dictionary."""
        all_news["status"] = news.get("status", "error")
        all_news["totalResults"] = news.get("totalResults", 0)
        all_news["category"] = news.get("category", None)
        all_news.setdefault("articles", []).extend(news.get("articles", []))
        return all_news

    def get_current_page_news(
            self,
            current_page: int,
            user_pagesize: int,
            filename: str | None = None
    ):
        """Retrieve cached news for the specified page and page size."""
        current_page_news: dict[str, Any] = {}
        path: str | Path = filename or config.CACHE_FILE_NAME
        try:
            with open(path, "r", encoding="utf-8") as f:
                news = json.load(f)

        except FileNotFoundError:
            return {}
        
        end_list: int = int(current_page * user_pagesize)
        start_list: int = end_list - user_pagesize

        current_page_news["articles"] = news.get("articles", [])[
            start_list:end_list
        ]
        current_page_news["status"] = news.get("status", "error")
        current_page_news["totalResults"] = news.get("totalResults", 0)
        current_page_news["category"] = news.get("category", None)
        logging.info(
            f"Success: found  {len(current_page_news['articles'])} " 
            "news in cache!"
        )
        return current_page_news
    

    def save_daily_stats_count(self, stats_name: str, count: int) -> bool:
        """Save daily statistics count into cache file."""

        path: str | Path = config.FILE_DAILY_STATS
        daily_stats: dict[str, int] = self.get_data_from_cache(filename=path)
        self.update_daily_stat(daily_stats, stats_name, count)
        
        log_label = stats_name.capitalize().replace("_", " ")
        self.daily_stats = daily_stats

        return self.save_to_json_file(
                    path, daily_stats, 
                    f"{log_label} saved (total="
                    f"{daily_stats[stats_name]}, "
                    f"date={daily_stats['date']})",
                    f"Error: {log_label} is not saved!"
                )
    
    def update_daily_stat(
            self, daily_stats: dict[str, int], stats_name: str, count: int
    ) -> None:
        """
        Update daily statistics: refresh date if needed and increment counter.
        """

        today = date.today().isoformat()
        if daily_stats.get("date") != today:
            daily_stats["date"] = today
            daily_stats[stats_name] = 0
        
        daily_stats[stats_name] = count + daily_stats.get(
                                                            stats_name, 0
                                                    )
        return