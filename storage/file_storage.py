import csv
import json
import logging
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

import config
from cli import exceptions
from models import DailyStats, NewsArticle

logger = logging.getLogger(__name__)


class FileStorage:


    def __init__(self):
        self.daily_stats = {}
        self.save_daily_stats_count("query_count", 0, save=False)

    def is_full_limit_query(self) -> bool:
        return self.daily_stats.get("query_count", 0) >= config.LIMIT_QUERY

    def is_full_limit_translator(self) -> bool:
        return (
            self.daily_stats.get("chars_count", 0) 
            >= config.LIMIT_TRANSLATOR
        )

    def save_to_json_file(
                self,
                path: Path,
                data: DailyStats | list[NewsArticle] | list[dict[str, Any]],
                message_log_success: str,
                message_log_error: str
            ) -> bool:
            """
            Save data into a JSON file, ensuring directory exists 
            and logging success or failure.
            """
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
            
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                logger.info(message_log_success)
                return True
            except (OSError, TypeError) as e:
                logger.warning("%s: %s", message_log_error, e)
                return False
            
    def export_to_json(
            self, news: list[NewsArticle], filename: Path | None = None
    ) -> None:
        """
        Export news data into a JSON file, using default or custom filename.
        """
        articles_dict = [asdict(article) for article in news]
        path = filename or config.JSON_EXPORT_FILE_NAME

        if not self.save_to_json_file(
            path, articles_dict, 
            "News is save in file",
            "Error: Failed to save news in file"
        ):
            raise exceptions.ExportError("Export in json file failed")
    
    def get_data_from_file(
            self, file_name: Path | None = None
            ) -> dict[str, Any]:
        """
        Load and return data from JSON file, 
        or empty dict if file is missing or invalid.
        """

        path = file_name or config.FILE_DAILY_STATS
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

    def save_daily_stats_count(
        self, stats_name: Literal["query_count", "chars_count"], count: int, save=True
    ) -> bool:
        """Save daily statistics count into stats file."""

        path: Path = config.FILE_DAILY_STATS
        data: dict[str, Any] = self.get_data_from_file(file_name=path)
        daily_stats: DailyStats = self.convert_to_dailystats(data)
        daily_stats = self.update_daily_stat(daily_stats, stats_name, count)
        
        log_label = stats_name.capitalize().replace("_", " ")
        self.daily_stats = daily_stats
        if not save:
            return True
        return self.save_to_json_file(
                    path, daily_stats, 
                    f"{log_label} saved (total="
                    f"{daily_stats[stats_name]}, "
                    f"date={daily_stats['date']})",
                    f"Error: {log_label} is not saved!"
                )

    def convert_to_dailystats(self, stats: dict[str, Any]) -> DailyStats:
        daily_stats: DailyStats = {
            "date": stats["date"],
            "query_count": stats["query_count"],
            "chars_count": stats["chars_count"],
        }
        return daily_stats


    def update_daily_stat(
            self,
            daily_stats: DailyStats,
            stats_name: Literal["query_count", "chars_count"],
            count: int
    ) -> DailyStats:
        """
        Update daily statistics: refresh date if needed and increment counter.
        """

        today = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
        if daily_stats.get("date") != today:
            daily_stats.update({
                "date": today,
                "query_count": 0,
                "chars_count": 0,
            })
        
        daily_stats[stats_name] = (
            count + daily_stats.get(stats_name, 0)
        )
        return daily_stats
    
    def export_to_csv(
            self, news: list[NewsArticle],
            filename: str | None = None
    ) -> None:
        """Export news data into a CSV file with predefined fieldnames."""
        try:
            path = filename or config.CSV_EXPORT_FILE_NAME
            articles_dict = [asdict(article) for article in news]
            with open(path, mode="w", newline="", encoding="utf-8-sig") as file:
                writer = csv.DictWriter(
                    file, fieldnames=config.FIELDNAMES, delimiter=";"
                )
                writer.writeheader()
                writer.writerows(articles_dict)
        except (OSError, TypeError, ValueError) as e:
            raise exceptions.ExportError("CSV export failed") from e
            