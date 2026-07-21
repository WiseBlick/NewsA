from models import Option
from datetime import timedelta


# NewsAPI
OPTION_SKIP = "skip"
CATEGORIES: list[str] = [
    "business", "entertainment", "general",
    "health", "science", "sports", "technology"
    ]
SORTED_BY = (
    Option(code=OPTION_SKIP, name="Without sorting"),
    Option(code="relevancy", name="Relevancy"),
    Option(code="popularity", name="Popularity"),
    Option(code="publishedAt", name="Published at"),
)
COUNTRIES = (
    Option(code=OPTION_SKIP, name="All country"),
    Option(code="ar", name="Argentina"),
    Option(code="at", name="Austria"),
    Option(code="au", name="Australia"),
    Option(code="be", name="Belgium"),
    Option(code="bg", name="Bulgaria"),
    Option(code="br", name="Brazil"),
    Option(code="ca", name="Canada"),
    Option(code="ch", name="Switzerland"),
    Option(code="cn", name="China"),
    Option(code="cz", name="Czech Republic"),
    Option(code="de", name="Germany"),
    Option(code="fr", name="France"),
    Option(code="gb", name="United Kingdom"),
    Option(code="gr", name="Greece"),
    Option(code="il", name="Israel"),
    Option(code="in", name="India"),
    Option(code="it", name="Italy"),
    Option(code="jp", name="Japan"),
    Option(code="kr", name="South Korea"),
    Option(code="lt", name="Lithuania"),
    Option(code="lv", name="Latvia"),
    Option(code="ru", name="Russian", blocked=True),
    Option(code="no", name="Norway"),
    Option(code="pl", name="Poland"),
    Option(code="se", name="Sweden"),
    Option(code="tr", name="Turkey"),
    Option(code="tw", name="Taiwan"),
    Option(code="ua", name="Ukraine"),
    Option(code="us", name="United States")
)
LANGUAGES = (
    Option(code=OPTION_SKIP, name="All languages"),
    Option(code="ar", name="Arabic"),
    Option(code="de", name="German"),
    Option(code="en", name="English"),
    Option(code="es", name="Spanish"),
    Option(code="fr", name="French"),
    Option(code="he", name="Hebrew"),
    Option(code="it", name="Italian"),
    Option(code="nl", name="Dutch"),
    Option(code="no", name="Norwegian"),
    Option(code="pt", name="Portuguese"),
    Option(code="ru", name="Russian", blocked=True),
    Option(code="sv", name="Swedish"),
    Option(code="ud", name="Urdu"),
    Option(code="zh", name="Chinese"),
)

# else
DATE_RANGE_CUSTOM = "custom"

DATA_RANGES = (
    Option(code=OPTION_SKIP, name="Search all dates"),
    Option(code="2d", name="Last 2 days"),
    Option(code="1w", name="Last week"),
    Option(code="30d", name="Last 30 days"),
    Option(code=DATE_RANGE_CUSTOM, name="Custom date range"),
)
TIME_RANGES = {
    "2d": timedelta(days=2),
    "1w": timedelta(weeks=1),
    "30d": timedelta(days=30),
}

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
CMD_PREV = "p"
CMD_NEXT = "n"
CMD_SAVE = "s"
CMD_BACK = "b"
