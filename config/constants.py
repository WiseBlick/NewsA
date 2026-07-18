# NewsAPI
CATEGORIES: list[str] = [
    "business", "entertainment", "general",
    "health", "science", "sports", "technology"
    ]
SORTED_BY: dict[str, str] = {
    "not": "Without sorting",
    "relevancy": "Relevancy   -   === This sort may not give all the news ===",
    "popularity": "Popularity   -  === This sort may not find news ===",
    "publishedAt": "Published at",
    }
COUNTRIES: dict[str, str] = {
    "not": "All country",
    "ar": "Argentina",
    "at": "Austria",
    "au": "Australia",
    "be": "Belgium",
    "bg": "Bulgaria",
    "br": "Brazil",
    "ca": "Canada",
    "ch": "Switzerland",
    "cn": "China",
    "cz": "Czech Republic",
    "de": "Germany",
    "fr": "France",
    "gb": "United Kingdom",
    "gr": "Greece",
    "il": "Israel",
    "in": "India",
    "it": "Italy",
    "jp": "Japan",
    "kr": "South Korea",
    "lt": "Lithuania",
    "lv": "Latvia",
    "ru": "Russian [BLOCKED]",
    "no": "Norway",
    "pl": "Poland",
    "se": "Sweden",
    "tr": "Turkey",
    "tw": "Taiwan",
    "ua": "Ukraine",
    "us": "United States",
    }
LANGUAGES: dict[str, str] = {
    "not": "All languages",
    "ar": "Arabic",
    "de": "German",
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "he": "Hebrew",
    "it": "Italian",
    "nl": "Dutch",
    "no": "Norwegian",
    "pt": "Portuguese",
    "ru": "Russian [BLOCKED]",
    "sv": "Swedish",
    "ud": "Urdu",
    "zh": "Chinese"
}
COUNTRIES_LIST = list(COUNTRIES.items())
LANGUAGES_LIST = list(LANGUAGES.items())
SORTED_BY_LIST = list(SORTED_BY.items())

# else
DATA_RANGE: dict[str | int, str] = {
    "not": "Search all dates",
    1: "Last 2 day",
    2: "Last week",
    3: "last 30 days",
    4: "Custom date range"
    }
DATA_RANGE_LIST = list(DATA_RANGE.items())
BLOCKED: list[str] = ["Russian"]

FIELDNAMES: list[str] = [
    "source_id", "source_name", "author", "published_at", "category", 
    "title", "description", "content", "count_char", "url", "image_url"
]

TRANSLATE_MODE: dict[int, list[int, str | list[str]]] = {
    1: [5, "title"],
    2: [3, ["title", "description"]]
    }

MIN_REQUIRED_PAGESIZE: dict[int, int] = {
    1: 3,
    2: 5,
    3: 6,
    4: 7,
    5: 8,
    6: 9,
}

EDIT_FROM = "e"
