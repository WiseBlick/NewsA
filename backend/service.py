import math
import re
import csv
import random
import logging
from datetime import datetime, timedelta

import config
from cli import error
from .cache import CacheService
from .api_client import NewsAPI



class NewsServices:
    """
    Service layer for working with NewsAPI.

    Provides higher-level methods that wrap around NewsAPI requests 
    and handle business logic such as filtering, validation, and 
    formatting of results. This class acts as an intermediary between 
    the raw API client (NewsAPI) and the application, ensuring that 
    data is processed and presented in a consistent way.
    """
    
    def __init__(self, translator):
        self.api = NewsAPI()
        self.cache = CacheService()
        self.translator = translator

        # Pagination state
        self.total_page = 0
        self.compensated_total_pages = 0
        self.current_page = 1

        # user parameters
        self.user_pagesize = 0
        self.params = {}
        self.endpoint_url = None
        self.date_from = False
        self.translate_mode = False

        # News statistics
        self.total_results = 0
        self.total_news_in_cache = 0
        
    def reset_query_state(self):
        """Reset previous query settings"""
        # Pagination state
        self.total_page = 0
        self.compensated_total_pages = 0
        self.current_page = 1

        # user parameters
        self.user_pagesize = 0
        self.params = {}
        self.endpoint_url = None
        self.date_from = False
        self.translate_mode = False

        # News statistics
        self.total_results = 0
        self.total_news_in_cache = 0

    def check_limit(self, translator=False):
        if self.cache.daily_stats.get(
            "query_count", 0
            ) >= config.LIMIT_QUERY:
            raise error.LimitQueryError()
        if translator:
            if self.cache.daily_stats.get(
                "chars_count", 0
                ) >= config.LIMIT_TRANSLATOR:
                raise error.LimitTranslatorError()
        return False

    def rand_news(self):
        """Get 3 random news"""
        all_news = []
        selected_categories = self.random_categories(count=3)
        logging.info("Finished random_categories method!")
        for i, (category, page) in enumerate(selected_categories, start=1):
            all_news.append(self.api.get_one_top_news(category, page))
            self.cache.save_daily_stats_count("query_count", 1)
            logging.info(f"Request {i} to NewsAPI finished")
        return all_news
    
    def random_categories(self, count=3):
        """randomly select categories"""
        category_counter = {}
        selected_categories = []
        for i in range(1, count + 1):
            category = random.choice(config.CATEGORIES)
            category_counter[category] = category_counter.get(category, 0) + 1
            selected_categories.append((category, category_counter[category]))
        return selected_categories
    
    def create_query(self, **kwargs):
        """Form dict params, clear cache and create query"""
        self.reset_query_state()
        self.form_params(**kwargs)
        self.cache.reset_cache()
    
    def form_params(self, **kwargs):
        """Form dict params"""
        params = {k: v for k, v in kwargs.items() if v != "not"}
        params["apiKey"] = config.API_KEY
        self.user_pagesize = params.get("pagesize", 3)
        self.endpoint_url = config.ENDPOINTS[params["endpoint"]]

        params = self.translate_option(params.get("translate", False), params)
        params = self.option_date(
            params.get("date_range_selection", False), params
        )
        params["page"] = params.get("page", 1)

        # Margin in % for stability of results
        params["pagesize"] = self.normalize_pagesize(params["pagesize"])
        self.params = params
        return self.params

    def normalize_pagesize(self, user_pagesize):
        calculated = math.ceil(
            user_pagesize * (1 + config.NORM_PAGESIZE / 100)
        )
        min_required = {1: 3, 2: 5, 3: 6, 4: 7, 5: 8, 6: 9}
        return max(calculated, min_required.get(user_pagesize, 0))

    def translate_option(self, translate_mode, params):
        if translate_mode:
            self.translate_mode = config.TRANSLATE_MODE[translate_mode][1]
            self.user_pagesize = config.TRANSLATE_MODE[translate_mode][0]
            params.pop("translate")
        return params
    
    def option_date(self, date_range_selection, params):
        """Get date range ('from' and 'to') based on user selection"""
        if not date_range_selection:
            return params
        params["to_date"] = datetime.now().replace(microsecond=0)
        if date_range_selection == 1:
            params["from_date"] = params["to_date"] - timedelta(days=1)    
        elif date_range_selection == 2:
            params["from_date"] = params["to_date"] - timedelta(weeks=1)
        else:
            params["from_date"] = params["to_date"] - timedelta(days=30)
        return params

    def update_current_page(self, page_direction):
        """Update current page index"""
        if page_direction in ("next", "prev"):
            if page_direction == "next":
                 self.current_page += 1
            if page_direction == "prev":
                 self.current_page -= 1
            logging.info(
                f"User chose '{page_direction}' option. "
                f"Current page {self.current_page}."
            )
            return True
        return False

    def page_exists_in_cache(self):
        """Check if the requested page exists in the cache."""
        available_cached_news = self.total_news_in_cache - (
                self.current_page * self.user_pagesize
            )
        if available_cached_news >= 0 or (
            self.params["page"] > self.compensated_total_pages
        ):
            return True
        return False
    
    def get_news(self, page_direction):
        """Scenario of pagination"""
        if self.update_current_page(page_direction):
            if self.page_exists_in_cache():
                return self.cache.get_current_page_news(
                    self.current_page, 
                    self.user_pagesize
                )
        return self.get_news_from_api()
    
    def get_news_from_api(self):
        news = self.load_news()
        if not news:
            return None
        
        if self.translate_mode:
            news, chars_count = self.translator.translate_by_key(
                    news, self.translate_mode
                )
            self.cache.save_daily_stats_count("chars_count", chars_count)

        self.cache.save_news(news)
        return self.cache.get_current_page_news(
                    self.current_page, 
                    self.user_pagesize
                )
         
    def load_news(self):
        """Load news from NewsAPI"""
        self.news_count = 0
        self.empty_responses_count = 0
        pack_news = {}

        while True:
            self.cache.save_daily_stats_count("query_count", 1)
            news = self.api.get_data_by_params(self.endpoint_url, self.params)

            if news.get("totalResults") == 0:
                return None
            
            pack_news, current_count = self.process_news_response(
                pack_news, news
            )
            
            if not self.should_continue_loading_news(current_count):
                return pack_news


    def should_continue_loading_news(self, current_count):
        """Decide whether to continue loading news"""
        self.news_count += current_count

        if current_count == 0:
                self.empty_responses_count += 1
                if self.empty_responses_count >= config.MAX_EMPTY_RESPONSES:
                    return False
                return True
        if (
            self.news_count >= self.user_pagesize
            or self.params["page"] > self.compensated_total_pages
        ):
            # Used to preload the last page
            if self.params["page"] == self.compensated_total_pages:
                return True
            
        return False
    
    def process_news_response(self, pack_news, news):
        """Gather and evaluate response data"""
        pack_news = self.build_news_dict(pack_news, news)
        self.page_counter()

        current_count = len(news.get("articles", []))
        self.total_results = news.get("totalResults", 0)
        logging.info(
            f"Finished request: got {current_count} news "
            f"(needed {self.user_pagesize}, "
            f"requested {self.params['pagesize']})"
        )
        self.update_page_stats(current_count)
        return pack_news, current_count

    def update_page_stats(self, current_count):

        self.total_news_in_cache += current_count

        if self.total_results > 0 and self.total_page == 0:
            self.compensated_total_pages = math.ceil(
                    self.total_results / self.params["pagesize"]
            )
            self.total_page = math.ceil(
                self.total_news_in_cache / self.user_pagesize
                )
        
    
    def build_news_dict(self, pack_news, news):
        """Merge API response data into the cumulative news dictionary."""
        pack_news["status"] = news.get("status", "error")
        pack_news["totalResults"] = news.get("totalResults", 0)
        pack_news["category"] = news.get("category", None)
        pack_news.setdefault("articles", []).extend(news.get("articles", []))
        return pack_news

    def page_counter(self):
        """Increment the 'page' parameter by 1."""
        self.params["page"] = self.params.get("page", 1) + 1
    
    def news_normalization(self, news):
        """News format normalization"""
        news_data = []
        count_char = None
        for values in news["articles"]:
            
            content = values.get("content")
            if isinstance(content, str):
                match = re.search(
                    r"\[\+(\d+)\s+chars\]", content
                )
                if match:
                    count_char = int(match.group(1))
            news_data.append(
                {
                "source_id": values["source"]["id"],
                "source_name": values["source"]["name"],
                "author": values.get("author", "Unknown"),
                "published_at": self.format_date(
                    values.get("publishedAt", None)
                    ),
                "category": news.get("category"),
                "title": values.get("title", "Unknown"),
                "description": values.get("description", "Missing"),
                "content": content,
                "count_char": count_char,
                "url": values.get("url"),
                "image_url": values.get("urlToImage")
                }
            )      
                      
        return news_data
          
    def check_blocked(self, country):
        """Check if country is blocked"""
        return country in config.BLOCKED
    

    def format_date(self, date):
        """Format date into a more readable view"""
        date = datetime.fromisoformat(date.replace("Z", "+00:00"))
        return date.strftime("%Y-%m-%d %H:%M")
    
    def has_next_or_previous_page(self) -> tuple[bool, bool]:
        """Return (prev_page, next_page) availability as booleans"""
        prev_page = self.current_page > 1
        next_page = self.total_results >= (
            self.params.get("pagesize", 5) * (self.current_page) + 1
        )
        # Show "next" option if one more news is available
        if self.total_news_in_cache > self.current_page * self.user_pagesize:
            next_page = True
        
        return prev_page, next_page
    
           
    def export_to_csv(self, news):
        """Export all news from database in file csv"""
        with open(
            config.CSV_EXPORT_FILE_NAME, mode="w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(
                file, fieldnames=config.FIELDNAMES, delimiter=";"
            )
            writer.writeheader()
            writer.writerows(news)