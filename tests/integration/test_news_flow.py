from unittest.mock import patch

import pytest

from backend.service import NewsService
from cli.interface import Interface
from models import NewsArticle
from storage.database import NewsStorage


@pytest.fixture
def service():
    service = NewsService()
    
    yield service

    service.db.close()

@pytest.fixture
def sample_news():
    return [
        NewsArticle(
            source_id="2",
            source_name="b",
            author="author",
            published_at="published_at",
            category="health",
            title="title",
            description="description",
            content="content",
            count_char=5,
            url="http",
            image_url="image_url"
        )
    ]

def test_data_base_flow(tmp_path, sample_news):
    db_path = tmp_path / "test.db"

    service = NewsService()
    service.db.close()

    service.db = NewsStorage(db_path)

    service.buffer.add_articles(sample_news)

    news_summary = service.save_news_to_db()
    assert news_summary["added_news"] == 1

    news = service.load_news_from_db()
    assert news[0].author == "author"
    assert news[0].image_url == "image_url"
    
    service.db.close()

def test_save_and_delete_news_flow(tmp_path, sample_news):
    db_path = tmp_path / "test.db"

    service = NewsService()
    service.db.close()

    service.db = NewsStorage(db_path)

    service.buffer.add_articles(sample_news)

    news_summary = service.save_news_to_db()
    assert news_summary["added_news"] == 1

    service.execute_news_action(1, sample_news)

    saved_news = service.load_news_from_db()
    assert saved_news == []

    service.db.close()

@patch("builtins.input")
def test_get_category(mock_input):
    interface = Interface()
    mock_input.return_value = "2"
    category = interface.ask_category()
    assert category == "entertainment"