import pytest

import config
from cli import error
from models import NewsArticle
from storage.news_buffer import NewsBuffer


@pytest.fixture
def buffer():
    return NewsBuffer()

def test_add_articles_len(buffer):
    buffer.add_articles([1, 2])
    buffer.add_articles([3, 4])
    assert len(buffer.news) == 4

def test_add_articles_list(buffer):
    buffer.add_articles([1, 2])
    buffer.add_articles([3, 4])
    assert buffer.news == [1, 2, 3, 4]

def test_clear_buffer(buffer):
    buffer.add_articles([2, 3])
    buffer.clear_buffer()
    assert len(buffer.news) == 0

def test_get_page_one(buffer):
    buffer.add_articles([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    result = buffer.get_page(1, 3)
    assert result == [1, 2, 3]

def test_get_page_four(buffer):
    buffer.add_articles([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    result = buffer.get_page(4, 3)
    assert result == [10]

def test_get_page_five(buffer):
    buffer.add_articles([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    result = buffer.get_page(5, 3)
    assert result == []

def test_get_page_pagesize_eleven(buffer):
    buffer.add_articles([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    result = buffer.get_page(1, 11)
    assert result == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]