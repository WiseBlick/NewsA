import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

API_KEY = os.getenv("API_KEY")
MAIL = os.getenv("MAIL")
CSV_EXPORT_FILE_NAME = Path("exports/news.csv")
JSON_EXPORT_FILE_NAME = Path("exports/news.json")
CACHE_FILE_NAME = Path("cache/news.json")
FILE_DAILY_STATS = Path("cache/query_count.json")

ENDPOINTS = {
    "top_news": "https://newsapi.org/v2/top-headlines",
    "everything": "https://newsapi.org/v2/everything",
    "sources": "https://newsapi.org/v2/sources"
}

LIMIT_PAGESIZE = 100
LIMIT_QUERY = 100
NORM_PAGESIZE = 30  # Margin in % for stability of results
MAX_EMPTY_RESPONSES = 3
LIMIT_TRANSLATOR = 45000
