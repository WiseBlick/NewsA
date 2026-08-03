import sys
import logging
import pytest
from unittest.mock import Mock, call, ANY, patch

import config
from models import NewsArticle
from backend.service import NewsService
from cli import error

from models import QueryParams
from cli.interface import Interface
from cli.info_display import InfoDisplay
from main import CliApp

@pytest.fixture
def cli():
    cli = CliApp()

    yield cli

    cli.service.db.close()

@pytest.fixture
def sample_news():
    return [
        NewsArticle(
            source_name="a",
            category="health",
            title="title",
            url="http",
            description="description"
        )
    ]

@pytest.fixture
def option():
    return {
        "endpoint": "everything",
        "q": "b1t",
        "language": "en",
        "sortBy": "publishedAt",
        "date_range_selection": config.DATE_RANGE_CUSTOM
    }

# test navigate_news_pages

def test_navigate_news_pages_return_command_back(cli, sample_news):
    cli.service.get_news = Mock(return_value=sample_news)
    cli.display_news = Mock()
    cli.service.has_next_or_previous_page = Mock(return_value=(False, True))
    cli.interface.get_navigation_input = Mock(return_value=config.CMD_BACK)

    cli.navigate_news_pages()

    cli.service.get_news.assert_called_once_with(None)
    cli.display_news.assert_called_once()
    cli.service.has_next_or_previous_page.assert_called_once()
    cli.interface.get_navigation_input.assert_called_once_with(
        False,
        True
    )

def test_navigate_news_pages_return_command_save(cli, sample_news):
    cli.service.get_news = Mock(return_value=sample_news)
    cli.display_news = Mock()
    cli.service.has_next_or_previous_page = Mock(return_value=(False, True))
    cli.interface.get_navigation_input = Mock(return_value=config.CMD_SAVE)
    cli._handle_save_news = Mock()

    cli.navigate_news_pages()

    cli.service.get_news.assert_called_once_with(None)
    cli.display_news.assert_called_once()
    cli.service.has_next_or_previous_page.assert_called_once()
    cli.interface.get_navigation_input.assert_called_once_with(
        False,
        True
    )
    cli._handle_save_news.assert_called_once()

def test_navigate_news_pages_three_commands(cli, sample_news):
    cli.service.get_news = Mock(side_effect=[
                                                sample_news,
                                                sample_news,
                                                sample_news
                                            ])
    cli.display_news = Mock()
    cli.service.has_next_or_previous_page = Mock(side_effect=[
                                                (False, True),
                                                (True, True),
                                                (False, True)
                                            ])
    cli.interface.get_navigation_input = Mock(side_effect=[
                                                (config.CMD_NEXT),
                                                (config.CMD_PREV),
                                                (config.CMD_BACK)
                                            ])

    cli.navigate_news_pages()

    cli.service.get_news.assert_has_calls([
        call(None),
        call(config.CMD_NEXT),
        call(config.CMD_PREV)
    ])
    assert cli.display_news.call_count == 3
    assert cli.service.has_next_or_previous_page.call_count == 3
    cli.interface.get_navigation_input.assert_has_calls([
        call(False, True),
        call(True, True),
        call(False, True),
    ])

def test_navigate_news_pages_catch_response_error(cli):

    cli.service.get_news = Mock(
        side_effect=error.StatusResponseError(
            status="error",
            code="apiKeyDisabled",
            api_message="Your API key has been disabled."
        )
    )
    cli.display_news = Mock()

    cli.navigate_news_pages()

    cli.display_news.assert_not_called()

def test_navigate_news_pages_catch_translation_error(cli):

    cli.service.get_news = Mock(
        side_effect=error.TranslationError("Unexpected export failure")
    )
    cli.display_news = Mock()

    cli.navigate_news_pages()

    cli.display_news.assert_not_called()

# test run_cli

@patch("builtins.input")
@patch("main.config.validate_settings")
def test_run_cli_execute_scenario_and_exit(mock_validate, mock_input, cli):
    mock_validate.return_value = []
    cli.display_menu = Mock()
    mock_input.side_effect = ["7", "0"]
    cli.display.about_project = Mock()
    cli.get_scenarios = Mock(return_value=(
        "About project",
        cli.display.about_project
    ))
    
    cli.run_cli()

    assert mock_validate.call_count == 1
    assert cli.display_menu.call_count == 2
    cli.get_scenarios.assert_called_once_with("7")
    assert mock_input.call_count == 2
    cli.display.about_project.assert_called_once()

@patch("main.config.validate_settings")
def test_run_cli_return_when_settings_invalid(mock_validate, cli):
    mock_validate.return_value = ["Error message"]
    cli.display_menu = Mock()
    
    cli.run_cli()
    mock_validate.assert_called_once()
    cli.display_menu.assert_not_called()

@patch("builtins.input")
@patch("main.config.validate_settings")
def test_run_cli_print_invalid_command(mock_validate, mock_input, cli):
    mock_validate.return_value = []
    cli.display_menu = Mock()
    mock_input.side_effect = ["invalid command", "0"]
    cli.get_scenarios = Mock(return_value=None)
    
    cli.run_cli()
    mock_validate.assert_called_once()
    assert cli.display_menu.call_count == 2
    cli.get_scenarios.assert_called_once_with("invalid command")

# test get_scenarios

def test_get_scenarios_return_scenario(cli):
    result = cli.get_scenarios("7")
    assert result[0] == "About project"
    assert result[1] == cli.display.about_project
    assert result is not None

def test_get_scenarios_return_none(cli):
    result = cli.get_scenarios("no command")
    assert result is None

# test run_random_news_scenario

def test_run_random_news_scenario_catch_limit_query_error(cli):
    cli.service.check_usage_limits = Mock(
        side_effect=error.LimitQueryError()
    )
    cli.service.fetch_random_news = Mock()
    cli.display_news = Mock()

    cli.run_random_news_scenario()

    cli.service.check_usage_limits.assert_called_once()
    cli.service.fetch_random_news.assert_not_called()
    cli.display_news.assert_not_called()

def test_run_random_news_scenario_success(cli, sample_news):
    cli.service.check_usage_limits = Mock()
    cli.service.fetch_random_news = Mock(return_value=sample_news)
    cli.display_news = Mock()
    cli.run_random_news_scenario()

    cli.service.check_usage_limits.assert_called_once()
    cli.service.fetch_random_news.assert_called_once()
    cli.display_news.assert_called_once_with(sample_news, display_stats=False)

# test run_top_news

def test_run_top_news_success(cli):
    cli.service.check_usage_limits = Mock()
    cli.interface.ask_category = Mock(return_value="business")
    cli.interface.ask_pagesize = Mock(return_value=8)
    cli.interface.ask_country = Mock(return_value="us")
    cli.service.create_query = Mock()
    cli.navigate_news_pages = Mock()

    cli.run_top_news()

    cli.service.check_usage_limits.assert_called_once()
    cli.interface.ask_category.assert_called_once()
    cli.interface.ask_pagesize.assert_called_once()
    cli.interface.ask_country.assert_called_once()
    cli.service.create_query.assert_called_once_with(
        endpoint="top_news",
        category="business",
        pageSize=8,
        country="us"
    )
    cli.navigate_news_pages.assert_called_once()

def test_run_top_news_catch_limit_query_error(cli):
    cli.service.check_usage_limits = Mock(
        side_effect=error.LimitQueryError()
    )
    cli.interface.ask_category = Mock()
    cli.interface.ask_pagesize = Mock()
    cli.interface.ask_country = Mock()
    cli.service.create_query = Mock()
    cli.navigate_news_pages = Mock()

    cli.run_top_news()

    cli.service.check_usage_limits.assert_called_once()
    cli.interface.ask_category.assert_not_called()
    cli.interface.ask_pagesize.assert_not_called()
    cli.interface.ask_country.assert_not_called()
    cli.service.create_query.assert_not_called()
    cli.navigate_news_pages.assert_not_called() 

# test run_keyword_top_news

def test_run_keyword_top_news_success(cli):
    cli.service.check_usage_limits = Mock()
    cli.interface.ask_keyword = Mock(return_value="b1t")
    cli.interface.ask_category = Mock(return_value="business")
    cli.interface.ask_pagesize = Mock(return_value=8)
    cli.interface.ask_country = Mock(return_value="us")
    cli.service.create_query = Mock()
    cli.navigate_news_pages = Mock()

    cli.run_keyword_top_news()

    cli.service.check_usage_limits.assert_called_once()
    cli.interface.ask_keyword.assert_called_once()
    cli.interface.ask_category.assert_called_once()
    cli.interface.ask_pagesize.assert_called_once()
    cli.interface.ask_country.assert_called_once()
    cli.service.create_query.assert_called_once_with(
        endpoint="top_news",
        q="b1t",
        category="business",
        pageSize=8,
        country="us"
    )
    cli.navigate_news_pages.assert_called_once()

def test_run_keyword_top_news_catch_limit_query_error(cli):
    cli.service.check_usage_limits = Mock(
        side_effect=error.LimitQueryError()
    )
    cli.interface.ask_keyword = Mock()
    cli.interface.ask_category = Mock()
    cli.interface.ask_pagesize = Mock()
    cli.interface.ask_country = Mock()
    cli.service.create_query = Mock()
    cli.navigate_news_pages = Mock()

    cli.run_keyword_top_news()

    cli.service.check_usage_limits.assert_called_once()
    cli.interface.ask_keyword.assert_not_called()
    cli.interface.ask_category.assert_not_called()
    cli.interface.ask_pagesize.assert_not_called()
    cli.interface.ask_country.assert_not_called()
    cli.service.create_query.assert_not_called()
    cli.navigate_news_pages.assert_not_called() 

# test run_everything_news

def test_run_everything_news_success(cli):
    cli.service.check_usage_limits = Mock()
    cli.interface.ask_keyword = Mock(return_value="b1t")
    cli.interface.ask_language = Mock(return_value="en")
    cli.interface.ask_pagesize = Mock(return_value=8)
    cli.interface.ask_sorted_by = Mock(return_value="publishedAt")
    cli.interface.ask_date_range = Mock(return_value="2d")
    cli.ask_date_from_and_to = Mock()
    cli.service.create_query = Mock()
    cli.navigate_news_pages = Mock()

    cli.run_everything_news()

    cli.service.check_usage_limits.assert_called_once()
    cli.interface.ask_keyword.assert_called_once()
    cli.interface.ask_language.assert_called_once()
    cli.interface.ask_pagesize.assert_called_once()
    cli.interface.ask_sorted_by.assert_called_once()
    cli.interface.ask_date_range.assert_called_once()
    cli.ask_date_from_and_to.assert_not_called()
    cli.service.create_query.assert_called_once_with(
        endpoint="everything",
        q="b1t",
        language="en",
        pageSize=8,
        sortBy="publishedAt",
        date_range_selection="2d"
    )
    cli.navigate_news_pages.assert_called_once()

def test_run_everything_news_catch_limit_query_error(cli):
    cli.service.check_usage_limits = Mock(
        side_effect=error.LimitQueryError()
    )
    cli.interface.ask_keyword = Mock()
    cli.interface.ask_language = Mock()
    cli.interface.ask_pagesize = Mock()
    cli.interface.ask_sorted_by = Mock()
    cli.interface.ask_date_range = Mock()
    cli.interface.ask_date_from_and_to = Mock()
    cli.service.create_query = Mock()
    cli.navigate_news_pages = Mock()

    cli.run_everything_news()

    cli.service.check_usage_limits.assert_called_once()
    cli.interface.ask_keyword.assert_not_called()
    cli.interface.ask_language.assert_not_called()
    cli.interface.ask_pagesize.assert_not_called()
    cli.interface.ask_sorted_by.assert_not_called()
    cli.interface.ask_date_range.assert_not_called()
    cli.interface.ask_date_from_and_to.assert_not_called()
    cli.service.create_query.assert_not_called()
    cli.navigate_news_pages.assert_not_called()

def test_run_everything_news_custom_date_range(cli):
    given_options = {
                "endpoint": "everything",
                "q": "b1t",
                "language": "en",
                "pageSize": 8,
                "sortBy": "publishedAt",
                "date_range_selection": config.DATE_RANGE_CUSTOM
            }
    taken_options = {
                    "endpoint": "everything",
                    "q": "b1t",
                    "language": "en",
                    "pageSize": 8,
                    "sortBy": "publishedAt",
                    "date_range_selection": config.DATE_RANGE_CUSTOM,
                    "from_date": "2026-07-28",
                    "to_date": "2026-07-30",
                }
    cli.service.check_usage_limits = Mock()
    cli.interface.ask_keyword = Mock(return_value="b1t")
    cli.interface.ask_language = Mock(return_value="en")
    cli.interface.ask_pagesize = Mock(return_value=8)
    cli.interface.ask_sorted_by = Mock(return_value="publishedAt")
    cli.interface.ask_date_range = Mock(
        return_value=config.DATE_RANGE_CUSTOM
    )
    cli.ask_date_from_and_to = Mock(return_value=taken_options)
    cli.service.create_query = Mock()
    cli.navigate_news_pages = Mock()

    cli.run_everything_news()

    cli.service.check_usage_limits.assert_called_once()
    cli.interface.ask_keyword.assert_called_once()
    cli.interface.ask_language.assert_called_once()
    cli.interface.ask_pagesize.assert_called_once()
    cli.interface.ask_sorted_by.assert_called_once()
    cli.interface.ask_date_range.assert_called_once()
    cli.ask_date_from_and_to.assert_called_once_with(given_options)
    cli.service.create_query.assert_called_once_with(
        endpoint="everything",
        q="b1t",
        language="en",
        pageSize=8,
        sortBy="publishedAt",
        date_range_selection=config.DATE_RANGE_CUSTOM,
        from_date="2026-07-28",
        to_date="2026-07-30"
    )
    cli.navigate_news_pages.assert_called_once()

# test show_news_from_db

def test_show_news_from_db_success(cli, sample_news):
    cli.service.load_news_from_db = Mock(return_value=sample_news)
    cli.display_news = Mock()
    cli.interface.ask_news_action = Mock(return_value=2)
    cli.handle_news_action = Mock()

    cli.show_news_from_db()
    cli.service.load_news_from_db.assert_called_once()
    cli.display_news.assert_called_once_with(sample_news, display_stats=False)
    cli.interface.ask_news_action.assert_called_once()
    cli.handle_news_action.assert_called_once_with(2, sample_news)

def test_show_news_from_db_no_news(cli):
    cli.service.load_news_from_db = Mock(return_value=[])
    cli.display_news = Mock()
    cli.interface.ask_news_action = Mock(return_value=2)
    cli.handle_news_action = Mock()

    cli.show_news_from_db()
    cli.service.load_news_from_db.assert_called_once()
    cli.display_news.assert_not_called()
    cli.interface.ask_news_action.assert_not_called()
    cli.handle_news_action.assert_not_called()

def test_show_news_from_db_back_to_menu(cli, sample_news):
    cli.service.load_news_from_db = Mock(return_value=sample_news)
    cli.display_news = Mock()
    cli.interface.ask_news_action = Mock(return_value=4)
    cli.handle_news_action = Mock()

    cli.show_news_from_db()
    cli.service.load_news_from_db.assert_called_once()
    cli.display_news.assert_called_once_with(sample_news, display_stats=False)
    cli.interface.ask_news_action.assert_called_once()
    cli.handle_news_action.assert_not_called()

# test run_translated_top_news

def test_run_translated_top_news_success(cli):
    cli.service.check_usage_limits = Mock()
    cli.interface.ask_translate_mode = Mock(return_value=1)
    cli.interface.ask_keyword = Mock(return_value="b1t")
    cli.interface.ask_sorted_by = Mock(return_value="publishedAt")
    cli.interface.ask_date_range = Mock(return_value="2d")
    cli.ask_date_from_and_to = Mock()
    cli.service.create_query = Mock()
    cli.service.set_translation_options = Mock()
    cli.navigate_news_pages = Mock()

    cli.run_translated_top_news()

    cli.service.check_usage_limits.assert_called_once()
    cli.interface.ask_translate_mode.assert_called_once()
    cli.interface.ask_keyword.assert_called_once()
    cli.interface.ask_sorted_by.assert_called_once()
    cli.interface.ask_date_range.assert_called_once()
    cli.ask_date_from_and_to.assert_not_called()
    cli.service.create_query.assert_called_once_with(
        endpoint="everything",
        q="b1t",
        language="en",
        sortBy="publishedAt",
        date_range_selection="2d"
    )
    cli.service.set_translation_options.assert_called_once_with(
        1, "uk"
    ) 
    cli.navigate_news_pages.assert_called_once() 

def test_run_translated_top_news_catch_limit_query_error(cli):
    cli.service.check_usage_limits = Mock(
        side_effect=error.LimitQueryError()
    )
    cli.interface.ask_translate_mode = Mock()
    cli.interface.ask_keyword = Mock()
    cli.interface.ask_sorted_by = Mock()
    cli.interface.ask_date_range = Mock()
    cli.interface.ask_date_from_and_to = Mock()
    cli.service.create_query = Mock()
    cli.service.set_translation_options = Mock()
    cli.navigate_news_pages = Mock()

    cli.run_translated_top_news()

    cli.service.check_usage_limits.assert_called_once()
    cli.interface.ask_translate_mode.assert_not_called()
    cli.interface.ask_keyword.assert_not_called()
    cli.interface.ask_sorted_by.assert_not_called()
    cli.interface.ask_date_range.assert_not_called()
    cli.interface.ask_date_from_and_to.assert_not_called()
    cli.service.create_query.assert_not_called()
    cli.service.set_translation_options.assert_not_called()
    cli.navigate_news_pages.assert_not_called()

def test_run_translated_top_news_custom_date_range(cli):
    given_options = {
                "endpoint": "everything",
                "q": "b1t",
                "language": "en",
                "sortBy": "publishedAt",
                "date_range_selection": config.DATE_RANGE_CUSTOM
            }
    taken_options = {
                    "endpoint": "everything",
                    "q": "b1t",
                    "language": "en",
                    "sortBy": "publishedAt",
                    "date_range_selection": config.DATE_RANGE_CUSTOM,
                    "from_date": "2026-07-28",
                    "to_date": "2026-07-30",
                }
    cli.service.check_usage_limits = Mock()
    cli.interface.ask_translate_mode = Mock(return_value=1)
    cli.interface.ask_keyword = Mock(return_value="b1t")
    cli.interface.ask_sorted_by = Mock(return_value="publishedAt")
    cli.interface.ask_date_range = Mock(
        return_value=config.DATE_RANGE_CUSTOM
    )
    cli.ask_date_from_and_to = Mock(return_value=taken_options)
    cli.service.create_query = Mock()
    cli.service.set_translation_options = Mock()
    cli.navigate_news_pages = Mock()

    cli.run_translated_top_news()

    cli.service.check_usage_limits.assert_called_once()
    cli.interface.ask_translate_mode.assert_called_once()
    cli.interface.ask_keyword.assert_called_once()
    cli.interface.ask_sorted_by.assert_called_once()
    cli.interface.ask_date_range.assert_called_once()
    cli.ask_date_from_and_to.assert_called_once_with(given_options)
    cli.service.create_query.assert_called_once_with(
        endpoint="everything",
        q="b1t",
        language="en",
        sortBy="publishedAt",
        date_range_selection=config.DATE_RANGE_CUSTOM,
        from_date="2026-07-28",
        to_date="2026-07-30"
    )
    cli.service.set_translation_options.assert_called_once()
    cli.navigate_news_pages.assert_called_once()

# test handle_news_action

@patch("builtins.print")
def test_handle_news_action_success(mock_print, cli, sample_news):
    cli.service.total_results = 20
    cli.display.news_action = Mock(return_value=("message", "log_message"))
    cli.service.execute_news_action = Mock()

    cli.handle_news_action(1, sample_news)

    cli.display.news_action.assert_called_once_with(1, 20)
    cli.service.execute_news_action.assert_called_once_with(1, sample_news)
    mock_print.assert_any_call("message")

@patch("builtins.print")
def test_handle_news_action_catch_export_error(mock_print, cli, sample_news):
    cli.service.total_results = 20
    cli.display.news_action = Mock(return_value=("message", "log_message"))
    cli.service.execute_news_action = Mock(side_effect=error.ExportError("e"))

    cli.handle_news_action(1, sample_news)

    cli.display.news_action.assert_called_once_with(1, 20)
    cli.service.execute_news_action.assert_called_once_with(1, sample_news)
    mock_print.assert_any_call("Failed to export data")

# test ask_date_from_and_to

def test_ask_date_from_and_to_success(cli, option):
    cli.interface.ask_date_from = Mock(return_value="2026-08-01")
    cli.interface.ask_date_to = Mock(return_value="2026-08-03")
    cli.service.format_date = Mock(side_effect=["2026-08-01", "2026-08-03"])

    cli.ask_date_from_and_to(option)

    cli.interface.ask_date_from.assert_called_once()
    cli.interface.ask_date_to.assert_called_once_with("2026-08-01")

    assert option["from_date"] == "2026-08-01"
    assert option["to_date"] == "2026-08-03"

def test_ask_date_from_and_to_retry_when_edit_from_selected(cli, option):
    cli.interface.ask_date_from = Mock(
        side_effect=["2026-08-01", "2026-07-20"]
    )
    cli.interface.ask_date_to = Mock(
        side_effect=[config.EDIT_FROM, "2026-08-03"]
    )
    cli.service.format_date = Mock(side_effect=["2026-07-20", "2026-08-03"])

    cli.ask_date_from_and_to(option)

    assert cli.interface.ask_date_from.call_count == 2
    assert cli.interface.ask_date_to.call_count == 2
    assert cli.service.format_date.call_count == 2
    cli.service.format_date.assert_has_calls([
        call("2026-07-20"),
        call("2026-08-03")
    ])
    assert option["from_date"] == "2026-07-20"
    assert option["to_date"] == "2026-08-03"
