import requests
import config
import logging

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
    
    def get_data_by_params(self, url, params):
        """Execute a request to NewsAPI with custom parameters"""
        news = {}
        response = requests.get(
            url, params=params, timeout=15
        )
        logging.info("Start request to NewsAPI!")
        try:
            response.raise_for_status()
            news = response.json()
            news["category"] = params.get("category")
        except Exception as e:
            logging.warning(f"Error on get data from NewsAPI! {e}")

        logging.info("Finished request to NewsAPI!")
        return news
    
    def get_one_top_news(self, category, page):
        """Get one news by parameters"""

        params = {
            "apiKey": config.API_KEY,
            "category": category,
            "pageSize": 4,
            "page": page,
        }
        response = requests.get(
                config.ENDPOINTS["top_news"], params=params, timeout=15
            )
        try:
            response.raise_for_status()
            data = response.json()
            data["category"] = category
            if len(data.get("articles", 0)) > 0:
                data["articles"] = [data["articles"][0]]
        except Exception as e:
            logging.warning(f"Error on get data from NewsAPI! {e}")
        logging.info("Finished request to NewsAPI!")
        return data

       

