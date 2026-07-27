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
        api_params = self._convert_to_api_params(query_params)
        try:
            response = requests.get(
                url, params=api_params, timeout=15
            )
            response.raise_for_status()
            response_data = response.json()
        except requests.exceptions.RequestException as e:
            raise error.NetworkError(str(e)) from e
        return response_data

    def _convert_to_api_params(
            self, query_params: QueryParams
    ) -> dict[str, Any]:
        api_params = {}
        for key, value in query_params.items():
            if key == "to_date":
                api_params["to"] = value
            elif key == "from_date":
                api_params["from"] = value
            else:
                api_params[key] = value
        return api_params
