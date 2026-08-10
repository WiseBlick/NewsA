from datetime import datetime, timedelta, timezone

import pytest

import config
from backend.input_parser import InputParser
from cli import exceptions
from models import Option


@pytest.fixture
def parser():
    return InputParser()

# test for validate_choice
def test_validate_choice_returns_number(parser):
    user_input = "3"
    start = 1
    end = 5
    
    result = parser.validate_choice(user_input, start, end)
    assert result == 3

def test_validate_choice_raises_not_a_number_error(parser):
    user_input = "abc"
    start = 1
    end = 5
    with pytest.raises(exceptions.NotANumberError):
        parser.validate_choice(user_input, start, end)

def test_validate_choice_raises_wrong_range_when_below_min(parser):
    user_input = "0"
    start = 1
    end = 5
    with pytest.raises(exceptions.WrongRangeError):
        parser.validate_choice(user_input, start, end)
    
def test_validate_choice_raises_wrong_range_when_above_max(parser):
    user_input = "6"
    start = 1
    end = 5
    with pytest.raises(exceptions.WrongRangeError):
        parser.validate_choice(user_input, start, end)

# test for category

def test_category_returns_selected_category(parser):
    user_input = "1"
    result = parser.category(user_input)
    assert result == config.CATEGORIES[0]

# test for clean_query

def test_clean_query_returns_correct_keyword(parser):
    user_input = "Olympic Games 2026"
    result = parser.clean_query(user_input)
    assert result == "Olympic Games 2026"

def test_clean_query_removes_special_characters(parser):
    user_input = "<> !,Games. </>"
    result = parser.clean_query(user_input)
    assert result == "Games"

def test_clean_query_returns_removes_space(parser):
    user_input = "   Olympic     Games    2026   "
    result = parser.clean_query(user_input)
    assert result == "Olympic Games 2026"

def test_clean_query_raises_empty_keyword(parser):
    user_input = ""
    with pytest.raises(exceptions.EmptyKeywordError):
        parser.clean_query(user_input)

def test_clean_query_when_special_characters(parser):
    user_input = "$#% ^#"
    with pytest.raises(exceptions.EmptyKeywordError):
        parser.clean_query(user_input)

# test pagesize

def test_pagesize_returns_integer(parser):
    user_input = "4"
    result = parser.pagesize(user_input)
    assert result == 4

# test sorted_by

def test_sorted_by_returns_list(parser):
    user_input = "1"
    result = parser.sorted_by(user_input)
    assert result == config.SORTED_BY[1]

# test country

def test_country_returns_list(parser):
    user_input = "1"
    result = parser.country(user_input)
    assert result == config.COUNTRIES[1]
    
    
# test language

def test_language_returns_list(parser):
    user_input = "1"
    result = parser.language(user_input)
    assert result == config.LANGUAGES[1]

# test date_range

def test_date_range_returns_list(parser):
    user_input = "1"
    result = parser.date_range(user_input)
    assert result == config.DATA_RANGES[1]

# test date_from

def test_date_from_returns_correct_date(parser):
    user_input = (
        datetime.now(timezone.utc) - timedelta(days=2)
    ).strftime("%Y-%m-%d")
    result = parser.date_from(user_input)
    assert result == (
        datetime.fromisoformat(user_input).replace(tzinfo=timezone.utc)
    )

def test_date_from_raises_invalid_date_range(parser):
    user_input = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    with pytest.raises(exceptions.InvalidDateRangeError):
        parser.date_from(user_input)

# test _parse_date_to

def test_parse_date_to_edit_from_date(parser):
    user_input = config.EDIT_FROM
    date_from = datetime.now(timezone.utc) - timedelta(days=5)
    result = parser._parse_date_to(user_input, date_from)
    assert result == config.EDIT_FROM

# test date_to

def test_date_to_returns_correct_date(parser):
    user_input = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    date_from = datetime.now(timezone.utc) - timedelta(days=2)
    expected = (
        datetime.fromisoformat(user_input).replace(tzinfo=timezone.utc)
    )
    result = parser.date_to(user_input, date_from)
    assert result == expected


def test_date_to_invalid_range_today(parser):
    user_input = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    date_from = datetime.now(timezone.utc)
    with pytest.raises(exceptions.InvalidDateRangeError):
        parser.date_to(user_input, date_from)

def test_date_to_invalid_range_tomorrow(parser):
    user_input = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    date_from = datetime.now(timezone.utc) + timedelta(days=1)
    with pytest.raises(exceptions.InvalidDateRangeError):
        parser.date_to(user_input, date_from)

# test parse_iso_date

def test_parse_iso_date_raises_invalid_date_format(parser):
    user_input = "2026.07.20"
    with pytest.raises(exceptions.InvalidDateFormatError):
        parser.parse_iso_date(user_input)

def test_parse_iso_date_format_no_characters(parser):
    user_input = ""
    with pytest.raises(exceptions.InvalidDateFormatError):
        parser.parse_iso_date(user_input)

# test choice_action

def test_choice_action_returns_integer(parser):
    user_input = "1"
    result = parser.choice_action(user_input)
    assert result == 1

# test translate

def test_translate_returns_integer(parser):
    user_input = "1"
    result = parser.translate(user_input)
    assert result == 1

# test check_blocked

def test_check_blocked_raises_blocked_error(parser):
    with pytest.raises(exceptions.BlockedError):
        parser.check_blocked(Option("ru", "Russia", True), "country")

# test navigation

def test_navigation_previous(parser):
    user_input = config.CMD_PREV
    prev_page = True
    next_page = False
    result = parser.navigation(user_input, prev_page, next_page)
    assert result == config.CMD_PREV

def test_navigation_next(parser):
    user_input = config.CMD_NEXT
    prev_page = True
    next_page = True
    result = parser.navigation(user_input, prev_page, next_page)
    assert result == config.CMD_NEXT

def test_navigation_save(parser):
    user_input = config.CMD_SAVE
    prev_page = True
    next_page = False
    result = parser.navigation(user_input, prev_page, next_page)
    assert result == config.CMD_SAVE

def test_navigation_back(parser):
    user_input = config.CMD_BACK
    prev_page = True
    next_page = False
    result = parser.navigation(user_input, prev_page, next_page)
    assert result == config.CMD_BACK

def test_navigation_raise_invalid_option_previous(parser):
    user_input = config.CMD_PREV
    prev_page = False
    next_page = False
    with pytest.raises(exceptions.InvalidOptionError):
        parser.navigation(user_input, prev_page, next_page)

def test_navigation_raise_invalid_option_next(parser):
    user_input = config.CMD_NEXT
    prev_page = False
    next_page = False
    with pytest.raises(exceptions.InvalidOptionError):
        parser.navigation(user_input, prev_page, next_page)

def test_navigation_raise_invalid_option_not_command(parser):
    user_input = ""
    prev_page = False
    next_page = False
    with pytest.raises(exceptions.InvalidOptionError):
        parser.navigation(user_input, prev_page, next_page)
