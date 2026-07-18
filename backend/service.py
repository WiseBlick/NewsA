import math
import re
import random
import logging
from typing import Any, Literal, Optional
from datetime import datetime, timedelta

import config
from models import NewsArticle
from models import DailyStats
from models import QueryParams
from storage.database import NewsStorage
from cli import error
from storage.file_storage import FileStorage
from .api_client import NewsAPI
from storage.news_buffer import NewsBuffer
from translation.translator_service import TranslatorService



class NewsService:
    """
    Service layer for working with NewsAPI.

    Provides higher-level methods that wrap NewsAPI requests and handle
    business logic such as filtering, validation, and formatting of results.
    Acts as an intermediary between the raw API client and the application,
    ensuring consistent data processing and presentation.
    """
    
    def __init__(self):
        self.api = NewsAPI()
        self.file_storage = FileStorage()
        self.db = NewsStorage(config.DATABASE_PATH)
        self.translator = TranslatorService()
        self.buffer = NewsBuffer()
        self._init_state()

    def _init_state(self) -> None:
        """Initialize or reset query state."""
        # Pagination state
        self.total_pages = 0
        self.compensated_total_pages = 0
        self.current_page = 1

        # user parameters
        self.user_pagesize = 0
        self.query_params = {}
        self.endpoint_url = None
        self.translate_mode = False
        self.language = "en"

        # News statistics
        self.total_results = 0
        self.total_news_in_buffer = 0
        
    def reset_query_state(self) -> None:
        """
        Reset pagination, user parameters, and statistics to initial state.
        """
        self._init_state()

    def check_usage_limits(self, translator: bool = False) -> None:
        """
        Check daily query and translator character limits. 
        Raises LimitQueryError or LimitTranslatorError if exceeded.
        """

        if self.file_storage.daily_stats.get(
            "query_count", 0
        ) >= config.LIMIT_QUERY:
            raise error.LimitQueryError()
        
        if translator:
            if self.file_storage.daily_stats.get(
                "chars_count", 0
            ) >= config.LIMIT_TRANSLATOR:
                raise error.LimitTranslatorError()

    def fetch_random_news(self) -> list[dict]:
        """Fetch three random news articles from different categories."""
        all_news = []
        selected_categories = self.get_random_categories(count=3)
        logging.info("Selected random categories.")
        for i, (category, page) in enumerate(selected_categories, start=1):
            all_news.append(self.api.fetch_one_top_news(category, page))
            self.file_storage.save_daily_stats_count("query_count", 1)
            logging.info("Completed request %s to NewsAPI.", i)
        self.total_results = 1
        return all_news
    
    def get_random_categories(self, count: int = 3) -> list[tuple[str, int]]:
        """
        Select random categories and track how many times each is chosen.
        """
        category_counter: dict[str, int] = {}
        selected_categories: list[tuple[str, int]] = []
        for _ in range(count):
            category = random.choice(config.CATEGORIES)
            category_counter[category] = category_counter.get(category, 0) + 1
            selected_categories.append((category, category_counter[category]))
        return selected_categories
    
    def create_query(self, **kwargs: Any) -> None:
        """Form dict query_params, clear buffer and create query"""
        self.reset_query_state()
        self.form_query_params(**kwargs)
        self.buffer.clear_buffer()
    
    def form_query_params(self, **kwargs: Any) -> None:
        """
        Form a dictionary of query parameters from kwargs, add API key, 
        set endpoint URL, apply options, and normalize values.
        """
        query_params: QueryParams = {
            k: v for k, v in kwargs.items() if v != "not"
        }
        query_params["apiKey"] = config.API_KEY
        self.endpoint_url: str = config.ENDPOINTS[query_params["endpoint"]]
        self.user_pagesize = query_params.get("pageSize", 3)
        query_params["pageSize"] = self.user_pagesize
        query_params = self.apply_date_range(
            query_params.get("date_range_selection", False), query_params
        )
        query_params["page"] = query_params.get("page", 1)
        # Margin in % for stability of results
        query_params["pageSize"] = self.normalize_pagesize(
            query_params["pageSize"]
        )
        self.query_params: QueryParams = query_params

    def normalize_pagesize(self, user_pagesize: int) -> int:
        calculated = math.ceil(
            user_pagesize * (1 + config.NORM_PAGESIZE / 100)
        )
        min_required = config.MIN_REQUIRED_PAGESIZE
        return max(calculated, min_required.get(user_pagesize, 0))
    
    def apply_date_range(
            self, date_range_selection: int, query_params: QueryParams
    )-> QueryParams:
        """
        Apply a date range ('from' and 'to') to query parameters based on 
        user selection.
        """
        if not date_range_selection:
            return query_params
        if date_range_selection != 4:
            date_to = datetime.now().replace(microsecond=0)
            query_params["to"] = date_to.strftime("%Y-%m-%dT%H:%M:%S")
            if date_range_selection == 1:
                time_range = timedelta(days=2)    
            elif date_range_selection == 2:
                time_range = timedelta(weeks=1)
            else:
                time_range = timedelta(days=30)
            date_from = date_to - time_range
            query_params["from"] = date_from.strftime("%Y-%m-%dT%H:%M:%S")
        query_params.pop("date_range_selection")
        return query_params

    def update_current_page(self, page_direction: str) -> bool:
        """Update the current page index based on navigation direction."""

        if page_direction in ("n", "p"):
            if page_direction == "n":
                 self.current_page += 1
            elif page_direction == "p":
                 self.current_page -= 1
            logging.info(
                "User chose '%s' option. "
                "Current page %s.",
                page_direction,
                self.current_page
            )
            return True
        return False

    def page_exists_in_buffer(self) -> bool:
        """Check if the requested page exists in the buffer."""
        available_buffered_news = self.total_news_in_buffer - (
                self.current_page * self.user_pagesize
            )
        if available_buffered_news >= 0 or (
            self.query_params["page"] > self.compensated_total_pages
        ):
            return True
        return False
    
    def get_news(
            self, page_direction: Literal["n", "p"]
    ) -> list[NewsArticle] | None:
        """
        Retrieve news for the next or previous page.
        """
        if self.update_current_page(page_direction):
            if self.page_exists_in_buffer():
                
                return self.buffer.get_page(
                    self.current_page, 
                    self.user_pagesize
                )
        return self.get_news_from_api()
    
    def get_news_from_api(self) -> list[NewsArticle] | None:
        """
        Retrieve news from the API, apply translation when enabled,
        add results to the buffer, and return articles for the current page.
        """

        pack_news = self.load_news()
        if not pack_news:
            raise error.InvalidResponseError(pack_news)
        
        if self.translate_mode:
            pack_news, chars_count = self.translator.translate_by_key(
                    pack_news, self.translate_mode
                )
            self.file_storage.save_daily_stats_count(
                "chars_count", chars_count
            )

        self.buffer.add_articles(pack_news)

        return self.buffer.get_page(
                    self.current_page, 
                    self.user_pagesize
                )
    
    def load_news(self) -> list[NewsArticle]:
        """
        Load news from NewsAPI with pagination, validate and process responses,
        and return aggregated results.
        """
        self.news_count: int = 0
        self.empty_responses_count: int = 0
        pack_news: list[NewsArticle] = []
        while True:
            self.file_storage.save_daily_stats_count("query_count", 1)
            response_data = self.api.fetch_news_by_params(
                self.endpoint_url,
                self.query_params
            )
            response_data = self.validate_response(response_data)
            self._update_response_metadata(response_data)
            news = self.normalize_articles(
                response_data,
                self.query_params.get("category")
            )
            pack_news, current_count = self.process_news_response(
                pack_news,
                news
            )
            if not self.should_continue_loading_news(current_count):
                return pack_news
    
    def validate_response(self, news: dict[str, Any]) -> dict[str, Any]:
        """
        Validate NewsAPI response and raise appropriate errors
        """
        if not news:
            raise error.InvalidResponseError(news)
        if news.get("status") == "error":
            status = news.get("status")
            code = news.get("code")
            api_message = news.get("message")
            raise error.StatusResponseError(status, code, api_message)
        if news.get("totalResults", 0) == 0:
            raise error.TotalResultsError(news.get("totalResults", 0))
        return news
    
    def _update_response_metadata(self, response_data: dict) -> None:
        """Update response metadata fields."""
        self.total_results = response_data.get("totalResults", 0)
        self.status = response_data.get("status")

    def process_news_response(
            self, pack_news: list[NewsArticle], news: list[NewsArticle]
    ) -> tuple[list[NewsArticle], int]:
        """
        Process API response: update news dict, counters, and page statistics.
        """
        pack_news.extend(news)
        self.query_params["page"] = self.query_params.get("page", 1) + 1
        current_count: int = len(news)
        logging.info(
            "Finished request: got %s news "
            "(needed %s, requested %s)",
            current_count,
            self.user_pagesize,
            self.query_params['pageSize']

        )
        self.update_page_stats(current_count)
        return pack_news, current_count

    def should_continue_loading_news(self, current_count: int) -> bool:
        """
        Determine if news loading should continue based on 
        counts and page limits.
        """

        self.news_count += current_count

        if current_count == 0:
                self.empty_responses_count += 1
                if self.empty_responses_count >= config.MAX_EMPTY_RESPONSES:
                    return False
                return True
        if (
            self.news_count >= self.user_pagesize
            or self.query_params["page"] > self.compensated_total_pages
        ):
            # Allow preloading of the last page
            if self.query_params["page"] == self.compensated_total_pages:
                return True
        return False
    
    def update_page_stats(self, current_count: int) -> None:
        """
        Update buffered news counters and calculate total pages if not set.
        """
        self.total_news_in_buffer += current_count
        
        if self.total_results > 0 and self.total_pages == 0:
            self.compensated_total_pages = math.ceil(
                    self.total_results / self.query_params["pageSize"]
            )
        self.total_pages = math.ceil(
            self.total_news_in_buffer / self.user_pagesize
            )
        
    def normalize_articles(
            self,
            news: dict[str, Any], 
            category: str | None
    ) -> list[NewsArticle]:
        """Normalize raw NewsAPI articles into a structured format."""
        news_data = []
        for values in news["articles"]:
            count_char = None
            content = values.get("content")
            if isinstance(content, str):
                match = re.search(
                    r"\[\+(\d+)\s+chars\]", content
                )
                if match:
                    count_char = int(match.group(1))
            
            article = NewsArticle(
                    source_id=values["source"]["id"],
                    source_name=values["source"]["name"],
                    author=values.get("author", "Unknown"),
                    published_at=self.normalize_date(
                        values.get("publishedAt", None)
                        ),
                    category=category,
                    title=values.get("title", "Unknown"),
                    description=values.get("description", "Missing"),
                    content=content,
                    count_char=count_char,
                    url=values.get("url"),
                    image_url=values.get("urlToImage")
                )     
            
            news_data.append(article)         
        return news_data

    def normalize_date(self, date: Optional[str]) -> Optional[str]:
        """Convert ISO 8601 date string into 'YYYY-MM-DD HH:MM' format."""
        if not date:
            return None
        try:
            dt = datetime.fromisoformat(date.replace("Z", "+00:00"))
            return dt.strftime("%Y-%m-%d %H:%M")
        except ValueError:
            return None
    
    def format_date(self, date_object: datetime) -> str:
        """Format datetime into NewsAPI-compatible string."""
        if date_object.time() == datetime.min.time():
            date_str = date_object.strftime("%Y-%m-%d")
        else:
            date_str = date_object.strftime("%Y-%m-%dT%H:%M:%S")
        return date_str
    
    def has_next_or_previous_page(self) -> tuple[bool, bool]:
        """Return (prev_page, next_page) availability as booleans"""
        prev_page = self.current_page > 1
        next_page = self.total_results >= (
            self.query_params.get("pageSize", 5) * (self.current_page) + 1
        )
        # Show "next" option if one more news is available
        if self.total_news_in_buffer > self.current_page * self.user_pagesize:
            next_page = True
        
        return prev_page, next_page
    
    def save_news_to_db(self) -> dict[str, int]:
        """
        Save buffered news articles into the database 
        """
        return self.db.save_news_to_db(
            self.buffer.news
        )
    
    def get_news_from_db(self):
        """Retrieve all saved news from the database"""
        news = self.db.get_news_from_db()
        self.total_results = len(news)
        return news
    
    def execute_news_action(
            self, choice: int, news: list[NewsArticle]
        ) -> None:
        """
        Execute the selected news action (delete, export to JSON or CSV).
        """
        function = {
            1: lambda: self.db.delete_saved_news(),
            2: lambda: self.file_storage.export_to_json(news),
            3: lambda: self.file_storage.export_to_csv(news),
        }
        return function[choice]()
    
    def get_daily_stats(self) -> DailyStats:
        """Return the current daily statistics stored in file storage."""
        return self.file_storage.daily_stats
    
    def set_translation_options(
            self, translate_mode: bool | int, language: str
    ) -> None:
        """
        Configures translation mode and language settings.
        """
        if translate_mode:
            self.translate_mode: str | list[str] = (
                config.TRANSLATE_MODE[translate_mode][1]
            )
            self.user_pagesize: int = config.TRANSLATE_MODE[translate_mode][0]
            self.query_params["pageSize"] = self.user_pagesize
        if language:
            self.language = language
        return