import logging
import math
import random
import re
from datetime import datetime, timezone
from typing import Any, cast

import config
from cli import exceptions
from models import DailyStats, NewsArticle, QueryParams
from storage.database import NewsStorage
from storage.file_storage import FileStorage
from storage.news_buffer import NewsBuffer
from translation.translator_service import TranslatorService

from .api_client import NewsAPI

logger = logging.getLogger(__name__)


class NewsService:
    """
    Service layer for working with NewsAPI.

    Provides higher-level methods that wrap NewsAPI requests and handle
    business logic such as filtering, validation, and formatting of results.
    Acts as an intermediary between the raw API client and the application,
    ensuring consistent data processing and presentation.
    """

    def __init__(
        self,
        api=None,
        file_storage=None,
        db=None,
        translator=None,
        buffer=None,
    ):
        self.api = api or NewsAPI()
        self.file_storage = file_storage or FileStorage()
        self.db = db or NewsStorage(config.DATABASE_PATH)
        self.translator = translator or TranslatorService()
        self.buffer = buffer or NewsBuffer()

        self._init_state()

    def _init_state(self) -> None:
        """Initialize or reset query state."""
        # Pagination state
        self.total_pages_in_buffer = 0
        self.compensated_total_pages = 0
        self.current_page = 1

        # user parameters
        self.user_pagesize = 0
        self.query_params: QueryParams = {"endpoint": "top-headlines"}
        self.endpoint_url: str | None = None
        self.translate_mode: str | list[str] | None = None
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
        """Check daily query and translator character limits."""

        if self.file_storage.is_full_limit_query():
            raise exceptions.LimitQueryError()
        
        if translator and self.file_storage.is_full_limit_translator():
            raise exceptions.LimitTranslatorError()

    def fetch_random_news(self) -> list[NewsArticle]:
        """Fetch three random news articles from different categories."""
        all_news = []
        selected_categories = self.get_random_categories(categories_count=3)
        logger.info("Selected random categories.")
        for i, (category, page) in enumerate(selected_categories, start=1):
            query_options = {
                        "endpoint": "top_news",
                        "category": category,
                        "pageSize": 1,
                        "page": page
                    }
            
            self.form_query_params(**query_options)
            news = self.api.fetch_news_by_params(
                self.endpoint_url,
                self.query_params
            )  
            normalized_news = self.normalize_articles(news, category)
            if normalized_news: 
                all_news.append(normalized_news[0])
            self.file_storage.save_daily_stats_count("query_count", 1)
            logger.info("Completed request %s to NewsAPI.", i)
            self.total_results += len(news.get("articles", []))
        return all_news
    
    def get_random_categories(self, categories_count: int = 3) -> list[tuple[str, int]]:
        """
        Select random categories and track how many times each is chosen.
        """
        category_counts: dict[str, int] = {}
        selected_categories: list[tuple[str, int]] = []
        for _ in range(categories_count):
            category = random.choice(config.CATEGORIES)
            category_counts[category] = category_counts.get(category, 0) + 1
            selected_categories.append((category, category_counts[category]))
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
        query_params = cast(
            QueryParams,
            {
                k: v
                for k, v in kwargs.items()
                if v != config.OPTION_SKIP
            }
        )
        query_params["apiKey"] = config.API_KEY
        self.endpoint_url = self.get_endpoint_url(query_params)
        self.user_pagesize = query_params.get("pageSize", 3)
        query_params = self.apply_date_range(query_params)
        query_params["page"] = query_params.get("page", 1)
        # Margin in % for stability of results
        query_params["pageSize"] = self.normalize_pagesize(self.user_pagesize)
        self.query_params = query_params

    def get_endpoint_url(self, query_params: QueryParams) -> str:
        endpoint = query_params.get("endpoint")

        if not endpoint:
            raise exceptions.InvalidEndpointError(endpoint)

        try:
            return config.ENDPOINTS[endpoint]
        except KeyError:
            raise exceptions.InvalidEndpointError(endpoint)
        
    def normalize_pagesize(self, user_pagesize: int) -> int:
        calculated = math.ceil(
            user_pagesize * (1 + config.NORM_PAGESIZE / 100)
        )
        min_required = config.MIN_REQUIRED_PAGESIZE
        return max(calculated, min_required.get(user_pagesize, 0))
    
    def apply_date_range(
            self, query_params: QueryParams
    )-> QueryParams:
        """
        Apply a date range ('from' and 'to') to query parameters based on 
        user selection.
        """
        selection = query_params.get("date_range_selection")
        if not selection:
            return query_params
        if selection != config.DATE_RANGE_CUSTOM:
            date_to = datetime.now(timezone.utc)
            query_params["to_date"] = date_to.strftime("%Y-%m-%dT%H:%M:%S")

            date_from = date_to - config.TIME_RANGES[selection]
            query_params["from_date"] = date_from.strftime("%Y-%m-%dT%H:%M:%S")
        query_params.pop("date_range_selection")
        return query_params

    def update_current_page(self, page_direction: str | None) -> bool:
        """Update the current page index based on navigation direction."""

        if page_direction in (config.CMD_NEXT, config.CMD_PREV):
            if page_direction == config.CMD_NEXT:
                 self.current_page += 1
            elif page_direction == config.CMD_PREV:
                 self.current_page -= 1
            logger.info(
                "User chose '%s' option. "
                "Current page %s.",
                page_direction,
                self.current_page
            )
            return True
        return False

    def has_page_in_buffer(self) -> bool:
        """Check if the requested page exists in the buffer."""
        available_buffered_news = self.total_news_in_buffer - (
                self.current_page * self.user_pagesize
            )
        return available_buffered_news >= 0 or (
            self.query_params["page"] > self.compensated_total_pages
        )
    
    def get_news(
            self, page_direction: str | None
    ) -> list[NewsArticle] | None:
        """
        Retrieve news for the next or previous page.
        """
        if self.update_current_page(page_direction) and (
            self.has_page_in_buffer()
        ):
                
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
            raise exceptions.InvalidResponseError(pack_news)
        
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
            self.total_results = response_data.get("totalResults", 0)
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
            raise exceptions.InvalidResponseError(news)
        if news.get("status") == "error":
            status = news.get("status")
            code = news.get("code")
            api_message = news.get("message")
            raise exceptions.StatusResponseError(status, code, api_message)
        if news.get("totalResults", 0) == 0:
            raise exceptions.TotalResultsError(news.get("totalResults", 0))
        return news

    def process_news_response(
            self, pack_news: list[NewsArticle], news: list[NewsArticle]
    ) -> tuple[list[NewsArticle], int]:
        """
        Process API response: update news dict, counters, and page statistics.
        """
        pack_news.extend(news)
        self.query_params["page"] = self.query_params.get("page", 1) + 1
        current_count: int = len(news)
        logger.info(
            "Finished request: got %s news "
            "(needed %s, requested %s)",
            current_count,
            self.user_pagesize,
            self.query_params.get("pageSize")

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
                return self.empty_responses_count < config.MAX_EMPTY_RESPONSES
                
        # if no more page
        if self.query_params["page"] > self.compensated_total_pages:
            return False
        # if last page, do preload
        if self.query_params["page"] == self.compensated_total_pages:
                return True
        # if not enough news loaded
        return (self.news_count < self.user_pagesize 
            and self.query_params["page"] < self.compensated_total_pages
        )
    
    def update_page_stats(self, current_count: int) -> None:
        """
        Update buffered news counters and calculate total pages if not set.
        """
        self.total_news_in_buffer += current_count
        
        if self.total_results > 0 and self.total_pages_in_buffer == 0:
            self.compensated_total_pages = math.ceil(
                    self.total_results / self.query_params["pageSize"]
            )
        self.total_pages_in_buffer = math.ceil(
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
            count_char = self.get_count_char(values.get("content"))
            article = NewsArticle(
                    source_id = values.get("source", {}).get("id"),
                    source_name = values.get("source", {}).get("name"),
                    author=values.get("author", "Unknown"),
                    published_at=self.normalize_date(
                        values.get("publishedAt", None)
                        ),
                    category=category,
                    title=values.get("title", "Unknown"),
                    description=values.get("description", "Missing"),
                    content=values.get("content"),
                    count_char=count_char,
                    url=values.get("url"),
                    image_url=values.get("urlToImage")
                )     
            
            news_data.append(article)         
        return news_data

    def get_count_char(self, content:str | None) -> int | None:
        """Extract the number of characters from a string 'content'."""
        if isinstance(content, str):
                match = re.search(
                    r"\[\+(\d+)\s+chars\]", content
                )
                if match:
                    return int(match.group(1))
        return None

    def normalize_date(self, date: str | None) -> str | None:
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

        # checking if more news can be downloaded
        next_page_index = self.query_params["pageSize"] * self.current_page
        next_page = self.total_results >= next_page_index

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
    
    def load_news_from_db(self):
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
            3: lambda: self.file_storage.export_to_csv(news)
        }
        return function[choice]()
    
    def get_daily_stats(self) -> DailyStats:
        """Return the current daily statistics stored in file storage."""
        return self.file_storage.daily_stats
    
    def set_translation_options(
            self, translate_mode: int, language: str
    ) -> None:
        """
        Configures translation mode and language settings.
        """
        self.translate_mode = (
            config.TRANSLATE_MODE[translate_mode][1]
        )
        self.user_pagesize = config.TRANSLATE_MODE[translate_mode][0]
        self.query_params["pageSize"] = self.normalize_pagesize(
            self.user_pagesize
        )
        self.language = language