import requests
import logging
from typing import Any


import config
from models import QueryParams
from cli import error


class NewsAPI():
    """
    Wrapper class for interacting with NewsAPI.

    Provides methods to send requests with different parameters 
    (e.g., date range, categories, keywords) and process responses. 
    Handles validation of user input, formatting of queries, and 
    extraction of useful fields such as article content, sources, 
    and statistics.
    """
    def fetch_news_by_params(
            self, url: str, query_params: QueryParams
    )-> dict[str, Any]:
        """
        Fetch news data from NewsAPI using custom parameters.
        """
        try:
            response = requests.get(
                url, params=query_params, timeout=15
            )
            response.raise_for_status()
            response_data = response.json()
        except requests.exceptions.RequestException as e:
            raise error.NetworkError(str(e)) from e
        return response_data
    
    def fetch_one_top_news(self, category: str, page: int)-> dict[str, Any]:
        """
        Fetch a single top news article from NewsAPI
        for the given category and page.
        """


        query_params: QueryParams = {
            "apiKey": config.API_KEY,
            "category": category,
            "pageSize": 4,
            "page": page,
        }
        data: dict[str, Any] = {}
        try:
            response = requests.get(
                config.ENDPOINTS["top_news"], params=query_params, timeout=15
            )
            response.raise_for_status()
            data = response.json()
            data["category"] = category
            articles = data.get("articles", [])
            if isinstance(articles, list) and articles:
                data["articles"] = [articles[0]]
        except Exception as e:
            logging.warning(
                "Error fetching top news from NewsAPI "
                "(category=%s, page=%s): %s",
                category,
                page,
                e
            )
        
        return data

       

