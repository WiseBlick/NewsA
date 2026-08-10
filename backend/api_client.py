from typing import Any

import requests

from cli import exceptions
from models import QueryParams


class NewsAPI:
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
        api_params = self._convert_to_api_params_keys(query_params)
        try:
            response = requests.get(
                url,
                params=api_params,
                timeout=15
            )
        except (
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError,
        ) as e:
            raise exceptions.NetworkError(str(e)) from e


        try:
            response.raise_for_status()
        except requests.exceptions.HTTPError as e:
            raise exceptions.APIError(str(e)) from e


        try:
            response_data = response.json()
        except requests.exceptions.JSONDecodeError as e:
            raise exceptions.ResponseFormatError(
                "Invalid JSON response"
            ) from e
        return response_data

    def _convert_to_api_params_keys(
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
