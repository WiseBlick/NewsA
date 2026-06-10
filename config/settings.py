import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")

ENDPOINTS = {
    "top_news": "https://newsapi.org/v2/top-headlines",
    "everything": "https://newsapi.org/v2/everything",
    "sources": "https://newsapi.org/v2/sources"
}

LIMIT_PAGESIZE = 100
NORM_PAGESIZE = 30  # Margin in % for stability of results
MAX_EMPTY_RESPONSES = 3