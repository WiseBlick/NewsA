from .api_client import NewsAPI
import math
from datetime import datetime, timedelta
import config
from .cache import CacheService
import re
import random


class NewsServices:
    """
    Service layer for working with NewsAPI.

    Provides higher-level methods that wrap around NewsAPI requests 
    and handle business logic such as filtering, validation, and 
    formatting of results. This class acts as an intermediary between 
    the raw API client (NewsAPI) and the application, ensuring that 
    data is processed and presented in a consistent way.
    """
    
    def __init__(self):
        self.api = NewsAPI()
        self.cache = CacheService()
        
        # Pagination state
        self.total_page = 0
        self.compensated_total_pages = 0
        self.current_page = 1

        # user parameters
        self.user_pagesize = 0
        self.params = {}
        self.endpoint_url = None
        self.date_from = False

        # News statistics
        self.total_results = 0
        self.total_news_count = 0
        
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

        # News statistics
        self.total_results = 0
        self.total_news_count = 0


    def rand_news(self):
        """Get 3 random news"""
        all_news = []
        selected_categories = self.random_categories(count=3)
        for category, page in selected_categories:
            self.cache.save_daily_query_count()
            all_news.append(self.api.get_one_top_news(category, page))
            
        return all_news
    
    def random_categories(self, count=3):
        """randomly select categories"""
        category_counter = {}
        selected_categories = []
        for i in range(1, count + 1):
            category = random.choice(config.ALL_CATEGORIES)
            category_counter[category] = category_counter.get(category, 0) + 1
            selected_categories.append((category, category_counter[category]))
        return selected_categories
    
    def create_query(self, **kwargs):
        """Form dict params, clear cache and create query"""
        self.reset_query_state()
        self.form_params(**kwargs)
        self.cache.reset_cache()
        
        return True
    
    def form_params(self, **kwargs):
        """Form dict params"""
        params = {k: v for k, v in kwargs.items() if v is not None}
        params["apiKey"] = config.API_KEY
        self.endpoint_url = config.ENDPOINTS[params["endpoint"]]

        if params.get("endpoint") == "everything":
            if params.get("date_range_selection") == 4:
                del params["date_range_selection"]
            else:
                params["from_date"], params["to_date"] = self.option_date(
                    params.get("date_range_selection", 3)
                    )
            
        params["page"] = params.get("page", 1)
        self.user_pagesize = params.get("pagesize", 5)

        # Margin in % for stability of results
        params["pagesize"] = math.ceil(
            self.user_pagesize * (1 + config.NORM_PAGESIZE / 100)
            )

        self.params = params
        return self.params
    
    def option_date(self, date_range_selection):
        """Get date range ('from' and 'to') based on user selection"""
        to_date = datetime.now().replace(microsecond=0)
        if date_range_selection == 1:
            from_date = to_date - timedelta(days=1)    
        elif date_range_selection == 2:
            from_date = to_date - timedelta(weeks=1)
        else:
            from_date = to_date - timedelta(days=30)
        return from_date.isoformat(), to_date.isoformat()

    def get_news(self, page_direction):
        """Scenario of pagination"""

        if page_direction in ("next", "prev"):
            if page_direction == "next":
                 self.current_page += 1
            if page_direction == "prev":
                 self.current_page -= 1

            current_page_news = self.cache.get_current_page_news(
                self.current_page, self.user_pagesize
                )
            len_articles = len(current_page_news.get("articles", 0))
            if (
                len_articles >= self.user_pagesize
                or self.params["page"] > self.compensated_total_pages
            ):
                if len_articles > 0:
                    self.extract_content_char_count(current_page_news["articles"])
                return current_page_news
            
        news = self.get_top_news()
        if not news:
            return None
        self.cache.save_news(news)
        current_page_news = self.cache.get_current_page_news(
            self.current_page, self.user_pagesize
            )
        if len(current_page_news.get("articles", 0)) > 0:
            self.extract_content_char_count(current_page_news["articles"])
        return current_page_news
         
    def get_top_news(self):
        """Get news from NewsAPI and save in cache"""
        # This flag is necessary to prevent excessive requests.
        empty_responses_count = 0
        news_count = 0
        pack_news = {}
        while True:
            self.cache.save_daily_query_count()
            news = self.api.get_data_by_params(self.endpoint_url, self.params)
            self.build_news_dict(pack_news, news)
            self.page_counter()
            current_count_of_news = len(news.get("articles", []))
            self.total_news_count += current_count_of_news
            news_count += current_count_of_news
            self.total_results = news.get("totalResults", 0)
            if self.total_results == 0:
                return pack_news
            if self.total_results > 0 and self.total_page == 0:
                self.compensated_total_pages = math.ceil(
                        self.total_results / self.params["pagesize"]
                        )
            self.total_page = math.ceil(
                self.total_news_count / self.user_pagesize
                )
            
            if current_count_of_news == 0:
                 empty_responses_count += 1
                 if empty_responses_count == config.MAX_EMPTY_RESPONSES:
                    return pack_news
                 continue
           
            if (
                news_count >= self.user_pagesize
                or self.params["page"] > self.compensated_total_pages
            ):
                # Used to preload the last page
                if self.params["page"] == self.compensated_total_pages:
                    continue
                return pack_news
            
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

    def extract_content_char_count(self, articles):
        """Extract character count from the 'content' field 
            and store it in 'count_char'"""
        for values in articles:
            values["count_char"] = None
            if values.get("content"):
                match = re.search(r"\[\+(\d+)\s+chars\]", values["content"])
                if match:
                    values["count_char"] = int(match.group(1))
                    del values["content"]
        return articles
    
    def validate_category(self, category_choice):
        """Return category name if valid"""
        if not 1 <= category_choice <= len(config.ALL_CATEGORIES):
                return None
        return config.ALL_CATEGORIES[category_choice-1]
    
    def validate_pagesize(self, pagesize_choice):
        """Check page size limit"""
        if not 1 <= pagesize_choice <= config.LIMIT_PAGESIZE:
                return None
        return pagesize_choice
    

    def validate_country(self, country_choice):
        """Check if country choice is valid"""
        blocked = None
        if not 1 <= country_choice <= len(config.COUNTRIES):
                return None, blocked
        chosen_key = config.COUNTRIES_LIST[country_choice - 1]
        blocked = self.check_blocked(chosen_key[1])
        return chosen_key, blocked

    def validate_language(self, language_choice):
        """Check if language choice is valid"""
        blocked = None
        if not 1 <= language_choice <= len(config.LANGUAGES):
                return None, blocked
        chosen_key = config.LANGUAGES_LIST[language_choice - 1]
        blocked = self.check_blocked(chosen_key[1])
        return chosen_key, blocked
    
    def validate_sorted_by(self, sorted_by_choice):
        """Check if sorted_by choice is valid"""
        if not 1 <= sorted_by_choice <= len(config.SORTED_BY):
                return None
        chosen_key = tuple(config.SORTED_BY.items())[sorted_by_choice - 1]
        return chosen_key
    
    def validate_from_to_option(self, from_to_option):
        """Validate date range option (1–4)"""
        if not 1 <= from_to_option <= 4:
                return None

        return from_to_option
    
    def validate_from(self, date_str: str):
        """Return parsed date if valid, else False and fixes the date 'from'"""
        try:
            date = datetime.fromisoformat(date_str)
            yesterday = datetime.today().date() - timedelta(days=1)
            if date.date() > yesterday:
                return False
            self.date_from = date

            if date.time() == datetime.min.time():
                return date.strftime("%Y-%m-%d")

            return date.strftime("%Y-%m-%dT%H:%M:%S")
        except ValueError:
            return False

    def validate_to(self, date_str: str):
        """Return parsed date if valid, else False"""
        try:
            date = datetime.fromisoformat(date_str)
            if not self.date_from:
                return False
            if date < self.date_from:
                return False
    
            if date.time() == datetime.min.time():
                return date.strftime("%Y-%m-%d")
            
            return date.strftime("%Y-%m-%dT%H:%M:%S")
        except ValueError:
            return False
          
    def check_blocked(self, country):
        """Check if country is blocked"""
        return country in config.BLOCKED
    
    def clean_query(self, text: str) -> str:
        """Clean the query string by removing unwanted characters and normalizing spaces"""
        
        text = " ".join(text.split())
        
        text = re.sub(r"[^a-zA-Z0-9а-яА-Я\s]", "", text)
        text = text.strip()
        return text

    def format_date(self, date):
        """Format date into a more readable view"""
        date = datetime.fromisoformat(date.replace("Z", "+00:00"))
        return date.strftime("%A, %d %B %Y %H:%M")
    
    def has_next_or_previous_page(self):
        """Return True/False if next or previous page is available"""
        prev_page = self.current_page > 1
        next_page = self.total_results >= (self.params.get("pagesize", 5) * (self.current_page) + 1)
        # Show "next" option if one more news is available
        if self.total_news_count > self.current_page * self.user_pagesize:
            next_page = True
        
        return prev_page, next_page