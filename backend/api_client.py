import requests
import logging
from typing import Any

import config
from cli import error
from models import NewsArticle

class NewsAPI():
    """
    Wrapper class for interacting with NewsAPI.

    Provides methods to send requests with different parameters 
    (e.g., date range, categories, keywords) and process responses. 
    Handles validation of user input, formatting of queries, and 
    extraction of useful fields such as article content, sources, 
    and statistics.
    """

    def __init__(self):
       pass
    
    def fetch_news_by_params(
            self, url: str, params: dict[str, Any]
    )-> dict[str, Any]:
        """
        Fetch news data from NewsAPI using custom parameters.
        """

        news: dict[str, Any] = {}
        response = requests.get(
            url, params=params, timeout=15
        )
        try:
            response.raise_for_status()
            news = response.json()
            news["category"] = params.get("category")
        except Exception as e:
            logging.warning(f"Error fetching data from NewsAPI: {e}")
        
        if news.get("status") == "error":
                raise error.StatusResponseError(news)
        return news
    
    def fetch_one_top_news(self, category: str, page: int)-> dict[str, Any]:
        """
        Fetch a single top news article from NewsAPI
        for the given category and page.
        """


        params = {
            "apiKey": config.API_KEY,
            "category": category,
            "pageSize": 4,
            "page": page,
        }
        data: dict[str, Any] = {}
        try:
            response = requests.get(
                config.ENDPOINTS["top_news"], params=params, timeout=15
            )
            response.raise_for_status()
            data = response.json()
            data["category"] = category
            articles = data.get("articles", [])
            if isinstance(articles, list) and articles:
                data["articles"] = [articles[0]]
        except Exception as e:
            logging.warning(
                f"Error fetching top news from NewsAPI "
                f"(category={category}, page={page}): {e}")
        
        return data

       

