import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")
MAIL = os.getenv("MAIL")
SETTING_ERROR = []

CSV_EXPORT_FILE_NAME = Path("exports/news.csv")
JSON_EXPORT_FILE_NAME = Path("exports/news.json")
FILE_DAILY_STATS = Path("stats/query_count.json")
DATABASE_PATH = Path("storage/news.db")

ENDPOINTS: dict[str, str] = {
    "top_news": "https://newsapi.org/v2/top-headlines",
    "everything": "https://newsapi.org/v2/everything",
    "sources": "https://newsapi.org/v2/sources"
}

LIMIT_PAGESIZE: int = 100
LIMIT_QUERY: int = 100
NORM_PAGESIZE: int = 30  # Margin in % for stability of results
MAX_EMPTY_RESPONSES: int = 3
LIMIT_TRANSLATOR: int = 45000

def validate_settings() -> list[str]:
    errors = []

    if not API_KEY:
        errors.append(
            "API_KEY is missing. Add it to .env or environment variables."
        )

    if not MAIL:
        errors.append(
            "MAIL is missing. Add it to .env or environment variables."
        )

    return errors