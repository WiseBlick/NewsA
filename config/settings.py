import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

API_KEY = os.getenv("API_KEY")
CSV_EXPORT_FILE_NAME = Path("exports/news.csv")
JSON_EXPORT_FILE_NAME = Path("exports/news.json")
CACHE_FILE_NAME = Path("cache/news.json")
FILE_NAME_QUERY_COUNT = Path("cache/query_count.json")

ENDPOINTS = {
    "top_news": "https://newsapi.org/v2/top-headlines",
    "everything": "https://newsapi.org/v2/everything",
    "sources": "https://newsapi.org/v2/sources"
}

LIMIT_PAGESIZE = 100
NORM_PAGESIZE = 30  # Margin in % for stability of results
MAX_EMPTY_RESPONSES = 3