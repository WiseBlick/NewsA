import logging
from pathlib import Path
import json
from datetime import date

import config


class CacheService:
    """
    Service class for managing cached data.

    Provides methods to load, save, and clear cached information 
    stored in JSON files. Ensures that repeated API requests or 
    computations can be avoided by reusing previously saved results. 
    Useful for improving performance and reducing redundant calls.
    """

    def __init__(self):
        self.current_query_count = {}

    def reset_cache(self):
        """Delete cached file if it exists"""
        if config.CACHE_FILE_NAME.exists():
            config.CACHE_FILE_NAME.unlink()
            return True
        else:
            return False 

    def save_news(self, new_news, filename=None):
        """Save all news from NewsAPI"""
        path = filename or config.CACHE_FILE_NAME
        news_from_cache = self.get_data_from_cache()
        all_news = self.build_news_dict(news_from_cache, new_news)

        self.save_to_json_file(
            path, all_news, 
            "News is save in cache",
            "Error: Failed to save news in cache"
        )

    def export_to_json(self, news, filename=None):
        """Export news data to JSON file"""
        path = filename or config.JSON_EXPORT_FILE_NAME

        self.save_to_json_file(
            path, news, 
            "News is save in file",
            "Error: Failed to save news in file"
        )

    def save_to_json_file(
            self, path, data, message_log_success, message_log_error
        ):
        """Save data to JSON file with logging"""
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logging.info(f"{message_log_success}")
            return True
        except Exception as e:
            logging.warning(f"{message_log_error}: {e}")
            return False
    
    def get_data_from_cache(self, filename=None):
        """Get data from cache file"""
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

    def build_news_dict(self, all_news, news):
        """Merge API response data into the cumulative news dictionary."""
        all_news["status"] = news.get("status", "error")
        all_news["totalResults"] = news.get("totalResults", 0)
        all_news["category"] = news.get("category", None)
        all_news.setdefault("articles", []).extend(news.get("articles", []))
        return all_news

    def get_current_page_news(
            self, current_page, user_pagesize, filename=None
        ):
        """Get news from cache for current page"""
        current_page_news = {}
        path = filename or config.CACHE_FILE_NAME
        try:
            with open(path, "r", encoding="utf-8") as f:
                news = json.load(f)

        except FileNotFoundError:
            return {}
        
        end_list = int(current_page * user_pagesize)
        start_list = end_list - user_pagesize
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
    
    
    def save_daily_query_count(self, filename=None):
        """Save the number of NewsAPI requests made today"""
        path = filename or config.FILE_NAME_QUERY_COUNT
        query_count_cache = self.get_data_from_cache(filename=path)

        if query_count_cache.get("date") != date.today().isoformat():
            query_count_cache["query_count"] = 0
            query_count_cache["date"] = date.today().isoformat()
        query_count_cache["query_count"] = 1 + query_count_cache.get(
            "query_count", 0
        )
        
        self.current_query_count = query_count_cache
        return self.save_to_json_file(
                    path, query_count_cache, 
                    f"Query count saved (total="
                    f"{query_count_cache['query_count']}, "
                    f"date={query_count_cache['date']})",
                    "Error: Query count is not saved!"
                )
    
   