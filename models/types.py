from typing import NotRequired
from typing import TypedDict, Literal

class DailyStats(TypedDict):
    query_count: int
    date: str
    chars_count: int

class QueryParams(TypedDict):
    endpoint: Literal["everything", "top-headlines"]

    category: NotRequired[str]
    q: NotRequired[str]

    pagesize: NotRequired[int]
    page: NotRequired[int]

    country: NotRequired[str]
    language: NotRequired[str]

    sortBy: NotRequired[str]

    date_range_selection: NotRequired[int]
    from_date: NotRequired[str]
    to_date: NotRequired[str]

    apiKey: NotRequired[str]