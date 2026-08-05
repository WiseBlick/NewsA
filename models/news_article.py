from dataclasses import dataclass


@dataclass
class NewsArticle:
    source_name: str
    title: str
    url: str

    category: str | None = None
    count_char: int | None = None
    content: str | None = None
    source_id: str | None = None
    author: str | None = None
    published_at: str | None = None
    description: str | None = None
    image_url: str | None = None