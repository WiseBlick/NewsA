import pytest
from datetime import datetime, timedelta

import config
from cli import error
from backend.input_parser import InputParser

# test for validate_choice
def test_validate_choice_returns_number():
    parser = InputParser()
    user_input = "3"
    start = 1
    end = 5
    
    result = parser.validate_choice(user_input, start, end)
    assert result == 3

def test_validate_choice_raises_not_a_number_error():
    parser = InputParser()
    user_input = "abc"
    start = 1
    end = 5
    with pytest.raises(error.NotANumberError):
        parser.validate_choice(user_input, start, end)

def test_validate_choice_raises_wrong_range_when_below_min():
    parser = InputParser()
    user_input = "0"
    start = 1
    end = 5
    with pytest.raises(error.WrongRangeError):
        parser.validate_choice(user_input, start, end)
    
def test_validate_choice_raises_wrong_range_when_above_max():
    parser = InputParser()
    user_input = "6"
    start = 1
    end = 5
    with pytest.raises(error.WrongRangeError):
        parser.validate_choice(user_input, start, end)

# test for category

def test_category_returns_selected_category():
    parser = InputParser()
    user_input = "1"
    result = parser.category(user_input)
    assert result == config.CATEGORIES[0]

# test for clean_query

def test_clean_query_returns_correct_keyword():
    parser = InputParser()
    user_input = "Olympic Games 2026"
    result = parser.clean_query(user_input)
    assert result == "Olympic Games 2026"

def test_clean_query_removes_special_characters():
    parser = InputParser()
    user_input = "<> !,Games. </>"
    result = parser.clean_query(user_input)
    assert result == "Games"

def test_clean_query_returns_removes_space():
    parser = InputParser()
    user_input = "   Olympic     Games    2026   "
    result = parser.clean_query(user_input)
    assert result == "Olympic Games 2026"

def test_clean_query_raises_empty_keyword():
    parser = InputParser()
    user_input = "     "
    with pytest.raises(error.EmptyKeywordError):
        result = parser.clean_query(user_input)

def test_clean_query_raises_empty_keyword_when_special_characters():
    parser = InputParser()
    user_input = "$#% ^#"
    with pytest.raises(error.EmptyKeywordError):
        parser.clean_query(user_input)

# test pagesize

def test_pagesize_returns_integer():
    parser = InputParser()
    user_input = "4"
    result = parser.pagesize(user_input)
    assert result == 4

# test sorted_by

def test_sorted_by_returns_list():
    parser = InputParser()
    user_input = "1"
    result = parser.sorted_by(user_input)
    assert result == config.SORTED_BY_LIST[1]

# test country

def test_country_returns_list():
    parser = InputParser()
    user_input = "1"
    result = parser.country(user_input)
    assert result == config.COUNTRIES_LIST[1]
    
    
# test language

def test_language_returns_list():
    parser = InputParser()
    user_input = "1"
    result = parser.language(user_input)
    assert result == config.LANGUAGES_LIST[1]

# test date_range

def test_date_range_returns_list():
    parser = InputParser()
    user_input = "1"
    result = parser.date_range(user_input)
    assert result == config.DATA_RANGE_LIST[1]

# test date_from

def test_date_from_returns_correct_date():
    parser = InputParser()
    user_input = (datetime.today() - timedelta(days=2)).strftime("%Y-%m-%d")
    result = parser.date_from(user_input)
    assert result == datetime.fromisoformat(user_input)

def test_date_from_raises_invalid_date_range():
    parser = InputParser()
    user_input = datetime.today().strftime("%Y-%m-%d")
    with pytest.raises(error.InvalidDateRangeError):
        parser.date_from(user_input)

# test _parse_date_to

def test_parse_date_to_edit_from_date():
    parser = InputParser()
    user_input = config.EDIT_FROM
    date_from = datetime.today() - timedelta(days=5)
    result = parser._parse_date_to(user_input, date_from)
    assert result == config.EDIT_FROM

# test date_to

def test_date_to_returns_correct_date():
    parser = InputParser()
    user_input = datetime.today().strftime("%Y-%m-%d")
    date_from = datetime.today() - timedelta(days=2)
    expected = datetime.fromisoformat(user_input)
    result = parser.date_to(user_input, date_from)
    assert result == expected


def test_date_to_invalid_range_today():
    parser = InputParser()
    user_input = datetime.today().strftime("%Y-%m-%d")
    date_from = datetime.today()
    with pytest.raises(error.InvalidDateRangeError):
        parser.date_to(user_input, date_from)

def test_date_to_invalid_range_tomorrow():
    parser = InputParser()
    user_input = datetime.today().strftime("%Y-%m-%d")
    date_from = datetime.today() + timedelta(days=1)
    with pytest.raises(error.InvalidDateRangeError):
        parser.date_to(user_input, date_from)

# test parse_iso_date

def test_parse_iso_date_raises_invalid_date_format():
    parser = InputParser()
    user_input = "2026.07.20"
    with pytest.raises(error.InvalidDateFormatError):
        parser.parse_iso_date(user_input)

def test_parse_iso_date_format_no_characters():
    parser = InputParser()
    user_input = ""
    with pytest.raises(error.InvalidDateFormatError):
        parser.parse_iso_date(user_input)

# test format_date_for_newsapi

def test_format_date():
    parser = InputParser()
    user_input = datetime.fromisoformat(datetime.today().strftime("%Y-%m-%d"))
    result = parser.format_date(user_input)
    assert result == user_input.strftime("%Y-%m-%d")

def test_format_date_with_time():
    parser = InputParser()
    user_input = datetime.fromisoformat(
        datetime.today().strftime("%Y-%m-%dT%H:%M:%S")
    )
    result = parser.format_date(user_input)
    assert result == user_input.strftime("%Y-%m-%dT%H:%M:%S")

# test delete_news

def test_delete_news_returns_integer():
    parser = InputParser()
    user_input = "1"
    result = parser.delete_news(user_input)
    assert result == 1

# test translate

def test_translate_returns_integer():
    parser = InputParser()
    user_input = "1"
    result = parser.translate(user_input)
    assert result == 1

# test check_blocked

def test_check_blocked_raises_blocked_error():
    parser = InputParser()
    with pytest.raises(error.BlockedError):
        parser.check_blocked("[BLOCKED] Test", "country")
