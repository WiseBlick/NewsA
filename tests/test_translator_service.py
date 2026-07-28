import pytest
import requests
from unittest.mock import Mock, call, patch

import config
from models import NewsArticle
from cli import error
from translation.translator_service import TranslatorService

@pytest.fixture
def trans():
    return TranslatorService()

# test translate_by_key

def test_translate_by_key_return_translated_title(trans):
    news = [NewsArticle(
        source_name="a",
        category="health",
        title="title",
        url="htttp",
        description="description"
    )]
    trans.translator.translate_batch = Mock(return_value=["заголовок"])
    translated_news, chars_count = trans.translate_by_key(news, "title")
    news[0].title = "заголовок"
    trans.translator.translate_batch.assert_called_once_with(["title"])
    assert translated_news == news
    assert chars_count == 5

def test_translate_by_key_return_translated_title_and_description(trans):
    news = [NewsArticle(
        source_name="a",
        category="health",
        title="title",
        url="htttp",
        description="description"
    )]
    trans.translator.translate_batch = Mock(return_value=["заголовок", "опис"])
    translated_news, chars_count = trans.translate_by_key(
        news, ["title", "description"]
    )
    news[0].title = "заголовок"
    news[0].description = "опис"
    trans.translator.translate_batch.assert_has_calls([
        call(["title"]), 
        call(["description"])
    ])
    assert translated_news == news
    assert chars_count == 16

    
def test_translate_by_key_raise_translation_error_on_unexpected_error(trans):
    news = [NewsArticle(
        source_name="a",
        category="health",
        title="title",
        url="htttp",
        description="description"
    )]
    trans.translator.translate_batch = Mock(
        side_effect=Exception("API error")
    )
    with pytest.raises(error.TranslationError):
        trans.translate_by_key(news, ["title", "description"])

def test_translate_by_key_translate_batch_return_timeout_error(trans):
    news = [NewsArticle(
        source_name="a",
        category="health",
        title="title",
        url="htttp",
        description="description"
    )]
    trans.translator.translate_batch = Mock(
        side_effect=requests.exceptions.Timeout()
    )
    translated_news, chars_count = trans.translate_by_key(
        news, ["title", "description"]
    )
    assert translated_news == news
    assert chars_count == 0
