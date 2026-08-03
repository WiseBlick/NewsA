import pytest
from datetime import date

import config
from cli.info_display import InfoDisplay

@pytest.fixture
def display():
    return InfoDisplay()

# test get_localized_labels

def test_get_localized_labels_uk(display):
    result = display.get_localized_labels("uk")

    assert result["author"] == "Автор"
    assert result["description"] == "Опис"

def test_get_localized_labels_en(display):
    result = display.get_localized_labels("en")

    assert result["author"] == "Author"

def test_get_localized_labels_unknown_language(display):
    result = display.get_localized_labels("de")

    assert result["author"] == "Author"

# test news_action

def test_news_action_delete(display):
    result = display.news_action(1, 10)

    assert result == (
        "All saved news have been deleted from the database.",
        ("Deleted %s saved news from database.", 10)
    )

def test_news_action_export_csv(display):
    result = display.news_action(2, 5)

    assert result[1][1] == 5