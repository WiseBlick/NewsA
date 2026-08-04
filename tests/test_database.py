import sqlite3
from datetime import datetime, timezone

import pytest

from models import NewsArticle
from storage.database import NewsStorage


@pytest.fixture
def db(tmp_path):
    db = NewsStorage(tmp_path / "news.db")

    yield db

    db.close()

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

def test_news_storage_create_connection(tmp_path):
    db_path = tmp_path / "news.db"
    
    storage = NewsStorage(str(db_path))

    assert storage.conn is not None
    assert storage.cursor is not None
    assert storage.conn.row_factory == sqlite3.Row
    assert isinstance(storage.created_at, datetime)
    assert storage.created_at.tzinfo == timezone.utc
    storage.close()

# test create_table

def test_create_table_creates_saved_news_table(db):
    db.create_table()
    result = db.cursor.execute(
        """
        SELECT name 
        FROM sqlite_master 
        WHERE type='table' AND name='saved_news'
        """
    )
    table = result.fetchone()

    assert table is not None

def test_create_table_has_required_columns(db):

    result = db.cursor.execute(
        "PRAGMA table_info(saved_news)"
    )
    columns = [
        row["name"]
        for row in result.fetchall()
    ]
    assert "title" in columns
    assert "category" in columns
    assert "url" in columns
    assert "count_char" in columns

# test save_news_to_db

def test_save_news_to_db_save_sample_news(db, sample_news):
    db.created_at = datetime(2026, 8, 2, 3, 30, tzinfo=timezone.utc)
    news_summary = db.save_news_to_db(sample_news)
    results = db.cursor.execute(
            "SELECT * FROM saved_news"
        )
    news = results.fetchall()
    assert news[0]["category"] == "health"
    assert news[0]["url"] == "http"
    assert news[0]["timestamp"] == "2026-08-02T03:30:00+00:00"
    assert news_summary["added_news"] == 1
    assert news_summary["skipped_news"] == 0
    assert len(news) == 1

def test_save_news_to_db_skip_invalid_insert(db, sample_news):
    db.cursor.execute(
        "DROP TABLE saved_news"
    )
    db.conn.commit()
    db.created_at = datetime(2026, 8, 2, 3, 30, tzinfo=timezone.utc)
    news_summary = db.save_news_to_db(sample_news)

    assert news_summary["added_news"] == 0
    assert news_summary["skipped_news"] == 1

def test_save_news_to_db_skip_empty_news_list(db):
    
    result = db.save_news_to_db([])

    assert result == {
        "added_news": 0,
        "skipped_news": 0
    }

# test get_news_from_db

def test_get_news_from_db_return_news(db, sample_news):
    db.created_at = datetime(2026, 8, 2, 3, 30, tzinfo=timezone.utc)
    db.save_news_to_db(sample_news)
    db.created_at = datetime(2026, 8, 1, 3, 30, tzinfo=timezone.utc)
    db.save_news_to_db(sample_news)
    result = db.get_news_from_db()
    assert result[0].author == "author"
    assert result[1].image_url == "image_url"
    assert isinstance(result[0], NewsArticle)
    assert len(result) == 2

def test_get_news_from_db_return_empty_list(db):
    result = db.get_news_from_db()
    assert result == []


# test delete_saved_news

def test_delete_saved_news(db, sample_news):
    db.created_at = datetime(2026, 8, 2, 3, 30, tzinfo=timezone.utc)
    db.save_news_to_db(sample_news)
    before_delete = db.cursor.execute(
        "SELECT * FROM saved_news"
    ).fetchall()

    assert len(before_delete) == 1

    db.delete_saved_news()

    after_delete = db.cursor.execute(
        "SELECT * FROM saved_news"
    ).fetchall()

    assert after_delete == []

def test_delete_saved_news_reset_autoincrement(db, sample_news):
    db.created_at = datetime(2026, 8, 2, 3, 30, tzinfo=timezone.utc)
    db.save_news_to_db(sample_news)

    db.delete_saved_news()
    db.created_at = datetime(2026, 8, 2, 3, 30, tzinfo=timezone.utc)
    db.save_news_to_db(sample_news)

    result = db.cursor.execute(
        "SELECT id FROM saved_news"
    )
    row = result.fetchone()

    assert row["id"] == 1

