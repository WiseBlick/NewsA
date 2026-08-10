import random
from datetime import datetime, timezone
from unittest.mock import ANY, Mock, call, patch

import pytest

import config
from backend.api_client import NewsAPI
from backend.service import NewsService
from cli import exceptions
from storage.database import NewsStorage
from storage.file_storage import FileStorage
from storage.news_buffer import NewsBuffer
from translation.translator_service import TranslatorService


@pytest.fixture
def service():
     return NewsService(
        api=Mock(spec=NewsAPI),
        file_storage=Mock(spec=FileStorage),
        db=Mock(spec=NewsStorage),
        translator=Mock(spec=TranslatorService),
        buffer=Mock(spec=NewsBuffer)
    )

# test check_usage_limits

def test_check_usage_limits_raise_limit_query(service):
    service.file_storage.is_full_limit_query.return_value = True
    with pytest.raises(exceptions.LimitQueryError):
        service.check_usage_limits(True)

def test_check_usage_limits_raise_limit_translator(service):
    service.file_storage.is_full_limit_query.return_value = False
    service.file_storage.is_full_limit_translator.return_value = True
    with pytest.raises(exceptions.LimitTranslatorError):
        service.check_usage_limits(True)

def test_check_usage_limits_passes_when_translator_false(service): # написати нормальний хід
    service.file_storage.is_full_limit_query.return_value = False
    service.file_storage.is_full_limit_translator.return_valu= False
    service.check_usage_limits(False)
    service.file_storage.is_full_limit_query.assert_called_once()
    service.file_storage.is_full_limit_translator.assert_not_called()

def test_check_usage_limits_passes_when_limits_not_reached(service):
    service.file_storage.is_full_limit_query.return_value = False
    service.file_storage.is_full_limit_translator.return_value = False
    service.check_usage_limits(True)
    service.file_storage.is_full_limit_query.assert_called_once()
    service.file_storage.is_full_limit_translator.assert_called_once()

# test fetch_random_news

def test_fetch_random_news_returns_news(service):
    category_list = [("business", 1), ("general", 1), ("general", 2)]
    news_dict = {
        "articles": [1, 2, 3, 4],
    }
    news_list1 = ["Article1", 2, 3, 4]
    news_list2 = ["Article2", 2, 3, 4]
    service.query_params = Mock()
    service.get_random_categories = Mock(return_value=category_list)
    service.form_query_params = Mock()
    service.api.fetch_news_by_params.side_effect = [
        news_dict,
        {},
        news_dict
    ]
    service.normalize_articles = Mock(side_effect=(news_list1, [], news_list2))
    service.total_results = 0
    result = service.fetch_random_news()
    service.normalize_articles.assert_has_calls([
        call(news_dict, "business"),
        call({}, "general"),
        call(news_dict, "general"),
    ])
    assert service.file_storage.save_daily_stats_count.call_count == 3
    assert service.total_results == 8
    assert len(result) == 2
    assert result == ["Article1", "Article2"]

def test_fetch_random_news_builds_correct_queries(service):
    category_list = [("business", 1), ("general", 1), ("general", 2)]
    news_dict = {
        "articles": [1, 2, 3, 4],
    }
    service.endpoint_url = "top_news"
    query = [{
        "endpoint": "top_news",
        "category": "business",
        "pageSize": 1,
        "page": 1
    },
    {
        "endpoint": "top_news",
        "category": "general",
        "pageSize": 1,
        "page": 1
    },
    {
        "endpoint": "top_news",
        "category": "general",
        "pageSize": 1,
        "page": 2
    }]
    def set_query_params(*args, **kwargs):
        service.query_params = query.pop(0)
    service.get_random_categories = Mock(return_value=category_list)
    service.form_query_params = Mock(side_effect=set_query_params)
    
    service.api.fetch_news_by_params.side_effect = [
        news_dict,
        {},
        news_dict
    ]
    service.normalize_articles = Mock(return_value=[])
    service.total_results = 0
    _ = service.fetch_random_news()
    service.get_random_categories.assert_called_once()
    assert service.form_query_params.call_count == 3
    assert service.api.fetch_news_by_params.call_count == 3
    service.api.fetch_news_by_params.assert_has_calls([
        call(
            "top_news", 
            {
                "endpoint": "top_news",
                "category": "business",
                "pageSize": 1,
                "page": 1
            }
        ),
        call(
            "top_news", 
            {
                "endpoint": "top_news",
                "category": "general",
                "pageSize": 1,
                "page": 1
            }
        ),
        call(
            "top_news", 
            {
                "endpoint": "top_news",
                "category": "general",
                "pageSize": 1,
                "page": 2
            }
        )
    ])

# test get_random_categories

@patch.object(random, "choice")
def test_get_random_categories_returns_three_category(mock_choice, service):
    categories_count = 3
    mock_choice.side_effect = ["business", "general", "general"]
    data = service.get_random_categories(categories_count)
    assert data == [
        ("business", 1),
        ("general", 1),
        ("general", 2),
    ]
    assert mock_choice.call_count == 3

# test form_query_params

def test_form_query_params_check_skip_option(service):
    service.form_query_params(
        first=1, second=2, third=config.OPTION_SKIP, endpoint="top_news"
    )
    assert service.endpoint_url == config.ENDPOINTS["top_news"]
    assert service.user_pagesize == 3
    assert service.query_params["apiKey"] == config.API_KEY
    assert service.query_params.get("pageSize") == 6
    assert service.query_params["first"] == 1
    assert service.query_params["second"] == 2
    assert "third" not in service.query_params

def test_form_query_params_check_all_assignment(service):
    service.apply_date_range = Mock(return_value={
        "apiKey": config.API_KEY,
        "endpoint": config.ENDPOINTS["top_news"]
    })
    service.normalize_pagesize = Mock(return_value=8)
    service.form_query_params(
        first=1, second=2, third=config.OPTION_SKIP, endpoint="top_news"
    )
    service.apply_date_range.assert_called_once_with(ANY)
    service.normalize_pagesize.assert_called_once_with(3)
    assert service.query_params.get("page") == 1
    assert service.query_params.get("pageSize") == 8

# test get_endpoint_url

def test_get_endpoint_url_return_endpoint(service):
    query_params = {
        "endpoint": "top_news"
    }
    result = service.get_endpoint_url(query_params)
    assert result == config.ENDPOINTS[query_params["endpoint"]]

def test_get_endpoint_url_raise_value_error_no_endpoint(service):
    query_params = {}
    with pytest.raises(exceptions.InvalidEndpointError):
        service.get_endpoint_url(query_params)

def test_get_endpoint_url_raise_value_error_invalid_endpoint(service):
    query_params = {
            "endpoint": "top_new"
        }
    with pytest.raises(exceptions.InvalidEndpointError):
        service.get_endpoint_url(query_params)

# test normalize_pagesize

def test_normalize_pagesize_returns_constant(service):
    result = service.normalize_pagesize(3)
    assert result == config.MIN_REQUIRED_PAGESIZE[3]

def test_normalize_pagesize_returns_calculated(service):
    result = service.normalize_pagesize(7)
    assert result == 10

# test apply_date_range

def test_apply_date_range_return_none(service):
    query_params = {
        "to_date": 1,
        "from_date": 2
    }
    result = service.apply_date_range(query_params)
    assert result is query_params

@pytest.mark.parametrize(
        "selection",
        ["2d", "1w", "30d"],
        ids=["2 days", "1 week", "30 days"]
)
@patch("backend.service.datetime")
def test_apply_date_range_applies_predefined_ranges(
    mock_datetime,
    service,
    selection
):
    query_params = {"date_range_selection": selection}
    fake_now = datetime(2025, 8, 10, 12, 30, 0, tzinfo=timezone.utc)
    mock_datetime.now.return_value = fake_now
    result = service.apply_date_range(query_params)
    date_from = fake_now - config.TIME_RANGES[selection]
    assert result["from_date"] == date_from.strftime("%Y-%m-%dT%H:%M:%S")
    assert result["to_date"] == fake_now.strftime("%Y-%m-%dT%H:%M:%S")

def test_apply_date_range_return_custom_date(service):
    query_params = {
        "to_date": "2026-06-17",
        "from_date": "2026-06-10",
        "date_range_selection": config.DATE_RANGE_CUSTOM
    }
    result = service.apply_date_range(query_params)
    assert result.get("date_range_selection", None) is None
    assert result["to_date"] == "2026-06-17"
    assert result["from_date"] == "2026-06-10"


# test update current page
def test_update_current_page_choosen_next_page(service):
    result = service.update_current_page(config.CMD_NEXT)
    assert service.current_page == 2
    assert result == True

def test_update_current_page_choosen_previous_page(service):
    service.current_page = 3
    result = service.update_current_page(config.CMD_PREV)
    assert service.current_page == 2
    assert result == True

def test_update_current_page_first_launch(service):
    assert service.update_current_page(None) == False
    assert service.current_page == 1

def test_has_page_in_buffer_returns_false(service):
    service.query_params = {}
    service.total_news_in_buffer = 10
    service.current_page = 2
    service.user_pagesize = 8
    service.query_params["page"] = 2
    service.compensated_total_pages = 6
    result = service.has_page_in_buffer()
    assert result == False

def test_has_page_in_buffer_returns_true_last_page(service):
    service.query_params = {}
    service.total_news_in_buffer = 10
    service.current_page = 2
    service.user_pagesize = 8
    service.query_params["page"] = 3
    service.compensated_total_pages = 2
    result = service.has_page_in_buffer()
    assert result == True

def test_has_page_in_buffer_returns_true_enough_article(service):
    service.query_params = {}
    service.total_news_in_buffer = 17
    service.current_page = 2
    service.user_pagesize = 8
    service.query_params["page"] = 3
    service.compensated_total_pages = 7
    result = service.has_page_in_buffer()
    assert result == True

# test get_news

def test_get_news_returns_news_from_buffer(service):
    service.update_current_page = Mock(return_value=True)
    service.has_page_in_buffer = Mock(return_value=True)
    service.buffer.get_page.return_value = ["A", "B"]
    service.get_news_from_api = Mock(return_value=["API"])
    result = service.get_news(config.CMD_NEXT)
    assert result == ["A", "B"]
    service.get_news_from_api.assert_not_called()
    service.buffer.get_page.assert_called_once()

def test_get_news__from_api_when_not_enough_buffer_news(service):
    service.update_current_page = Mock(return_value=True)
    service.has_page_in_buffer = Mock(return_value=False)
    service.buffer.get_page.return_value = ["A", "B"]
    service.get_news_from_api = Mock(return_value=["API"])
    result = service.get_news(config.CMD_NEXT)
    assert result == ["API"]
    service.has_page_in_buffer.assert_called_once()
    service.get_news_from_api.assert_called_once()
    service.buffer.get_page.assert_not_called()

# test get_news_from_api

def test_get_news_from_api_returns_news_from_buffer(service):
    service.load_news = Mock(return_value=["A", "B", "C", "pit"])
    service.buffer.get_page.return_value = ["pit"]
    result = service.get_news_from_api()
    service.load_news.assert_called_once()
    service.translator.translate_by_key.assert_not_called()
    service.file_storage.save_daily_stats_count.assert_not_called()
    service.buffer.add_articles.assert_called_once_with(["A", "B", "C", "pit"])
    service.buffer.get_page.assert_called_once_with(1, 0)

    assert result == ["pit"]

def test_get_news_from_api_return_translated_news(service):
    service.load_news = Mock(return_value=["rabbit", "bird", "bold", "pit"])
    service.translate_mode = "title"
    service.translator.translate_by_key.return_value = (
        ["rabbit", "bird", "сміливий", "pit"],
        4
    )
    service.buffer.get_page.return_value = ["pit"]
    result = service.get_news_from_api()
    service.translator.translate_by_key.assert_called_once_with(
        ["rabbit", "bird", "bold", "pit"], "title"
    )
    service.file_storage.save_daily_stats_count.assert_called_once_with(
        "chars_count", 4
    )
    assert result == ["pit"]

def test_get_news_from_api_raise_invalid_response(service):
    service.load_news = Mock(return_value=[])
    with pytest.raises(exceptions.InvalidResponseError):
        service.get_news_from_api()

# test load_news

def test_load_news_good_response(service):
    dict_news = {
        "A": "a",
        "B": "b"
    }
    service.api.fetch_news_by_params.return_value = dict_news
    service.validate_response = Mock(return_value=dict_news)
    service.normalize_articles = Mock(return_value=["a", "b"])
    service.process_news_response = Mock(return_value=(["a", "b"], 10))
    service.should_continue_loading_news = Mock(return_value=False)
    result = service.load_news()
    service.file_storage.save_daily_stats_count.assert_called_once_with(
        "query_count", 1
    )
    service.api.fetch_news_by_params.assert_called_once_with(
        None, service.query_params
    )
    service.validate_response.assert_called_once_with(dict_news)
    service.normalize_articles.assert_called_once_with(dict_news, None)
    service.process_news_response.assert_called_once_with([], ["a", "b"])
    service.should_continue_loading_news.assert_called_once_with(10)
    assert result == ["a", "b"]

def test_load_news_retries_until_should_continue_returns_false(service):
    dict_news = {
        "A": "a",
        "B": "b"
    }
    service.api.fetch_news_by_params.return_value = dict_news
    service.validate_response = Mock(return_value=dict_news)
    service.normalize_articles = Mock(return_value=["a", "b"])
    service.process_news_response = Mock(return_value=(["a", "b"], 10))
    service.should_continue_loading_news = Mock(side_effect=[True, False])
    result = service.load_news()
    assert service.api.fetch_news_by_params.call_count == 2
    assert service.should_continue_loading_news.call_count == 2
    assert result == ["a", "b"]

# test validate_response
 
def test_validate_response_raise_status_error(service):
    news = {
        "status": "error"
    }
    with pytest.raises(exceptions.StatusResponseError):
        service.validate_response(news)

def test_validate_response_raise_invalid_response(service):
    news = {}
    with pytest.raises(exceptions.InvalidResponseError):
        service.validate_response(news) 

def test_validate_response_raise_status_response(service):
    news = {
        "status": "error",
        "totalResults": 0
    }
    with pytest.raises(exceptions.StatusResponseError):
        service.validate_response(news)

def test_validate_response_raise_total_result(service):
    news = {
        "status": "ok",
        "totalResults": 0
    }
    with pytest.raises(exceptions.TotalResultsError):
        service.validate_response(news)

# test process_news_response

def test_process_news_response(service):
    service.update_page_stats = Mock()
    service.query_params = {"page": 1}
    pack_news, current_count = service.process_news_response(
        ["c"], ["a", "b", "f"]
    )
    assert pack_news == ["c", "a", "b", "f"]
    assert service.query_params["page"] == 2
    assert current_count == 3
    service.update_page_stats.assert_called_once_with(3)

# test should_continue_loading_news

def test_should_continue_loading_news_false_when_enough_news(service):
    service.news_count = 0
    service.user_pagesize = 4
    service.query_params["page"] = 2
    service.compensated_total_pages = 6
    result = service.should_continue_loading_news(5)
    assert service.news_count == 5
    assert result == False

def test_should_continue_loading_news_true_when_not_enough_news(service):
    service.news_count = 0
    service.user_pagesize = 4
    service.query_params["page"] = 2
    service.compensated_total_pages = 6
    result = service.should_continue_loading_news(3)
    assert service.news_count == 3
    assert result == True

def test_should_continue_loading_news_false_when_pages_exhausted(service):
    service.news_count = 0
    service.user_pagesize = 4
    service.query_params["page"] = 7
    service.compensated_total_pages = 6
    result = service.should_continue_loading_news(3)
    assert service.news_count == 3
    assert result == False

def test_should_continue_loading_news_true_for_last_page_preload(service):
    service.news_count = 0
    service.user_pagesize = 4
    service.query_params["page"] = 6
    service.compensated_total_pages = 6
    result = service.should_continue_loading_news(6)
    assert service.news_count == 6
    assert result == True
# test update_page_stats

def test_update_page_stats_initializes_compensated_total_pages(service):
    service.total_news_in_buffer = 4
    service.user_pagesize = 5
    service.total_pages_in_buffer = 0
    service.total_results = 50
    service.query_params["pageSize"] = 8
    service.update_page_stats(10)
    assert service.total_news_in_buffer == 14
    assert service.compensated_total_pages == 7
    assert service.total_pages_in_buffer == 3
    service.update_page_stats(9)
    assert service.total_news_in_buffer == 23
    assert service.compensated_total_pages == 7
    assert service.total_pages_in_buffer == 5

def test_update_page_stats_omitted_compensated_total_pages(service):
    service.total_news_in_buffer = 14
    service.user_pagesize = 5
    service.total_pages_in_buffer = 3
    service.total_results = 50
    service.query_params["pageSize"] = 8
    service.update_page_stats(9)
    assert service.total_news_in_buffer == 23
    assert service.compensated_total_pages == 0
    assert service.total_pages_in_buffer == 5

# test normalize_article

def test_normalize_article_correct_path(service):
    news = {
        "articles": [
            {
                "source": {
                    "id": "bbc",
                    "name": "BBC"
                },
                "author": "John",
                "publishedAt": "2025-01-01T10:00:00Z",
                "title": "Title",
                "description": "Description",
                "content": "Content [+100 chars]",
                "url": "https://example.com",
                "urlToImage": "https://example.com/image.jpg"
            }
        ]
    }
    service.get_count_char = Mock(return_value=120)
    service.normalize_date = Mock(return_value="2026-05-12")
    result_list = service.normalize_articles(news, "Health")
    service.get_count_char.assert_called_once_with(
        news["articles"][0]["content"]
    )
    service.normalize_date.assert_called_once_with(
        news["articles"][0]["publishedAt"]
    )
    assert result_list[0].category == "Health"
    assert result_list[0].count_char == 120
    assert result_list[0].published_at == "2026-05-12"

def test_normalize_article_empty_dict(service):
    news = {
        "articles": [
            {}
        ]
    }
    service.get_count_char = Mock(return_value=120)
    service.normalize_date = Mock(return_value=None)
    result_list = service.normalize_articles(news, "Health")
    articles = result_list[0]
    assert articles.source_id == None
    assert articles.source_name == None
    assert articles.author == "Unknown"
    assert articles.published_at == None
    assert articles.title == "Unknown"
    assert articles.description == "Missing"
    assert articles.content == None
    assert articles.url == None
    assert articles.image_url == None

# test get_count_char

def test_get_count_char_returns_int_when_pattern_found(service):
    result = service.get_count_char("Content [+100 chars]")
    assert result == 100

def test_get_count_char_returns_none_when_pattern_missing(service):
    result = service.get_count_char("Content")
    assert result == None

def test_get_count_char_returns_none_when_input_none(service):
    result = service.get_count_char(None)
    assert result == None

# test normalize_date

def test_normalize_date_no_date(service):
    date = None
    result = service.normalize_date(date)
    assert result == None

def test_normalize_date_returns_formated_date(service):
    date = "2026-07-21T12:34:56Z"
    result = service.normalize_date(date)
    assert result == "2026-07-21 12:34"

def test_normalize_date_raise_(service):
    date = "test"
    result = service.normalize_date(date)
    assert result == None

# test format_date

def test_format_date_without_time(service):
    date_object = datetime(2026, 8, 4, 00, 00, tzinfo=timezone.utc)
    result = service.format_date(date_object)
    assert result == date_object.strftime("%Y-%m-%d")

def test_format_date_with_time(service):
    date_object = datetime(2026, 8, 4, 12, 30, tzinfo=timezone.utc)
    result = service.format_date(date_object)
    assert result == date_object.strftime("%Y-%m-%dT%H:%M:%S")

# test has_next_or_previous_page

def test_returns_no_previous_page_on_first_page(service):
    service.current_page = 1
    service.total_results = 66
    service.query_params["pageSize"] = 8
    service.total_news_in_buffer = 7
    service.user_pagesize = 5
    prev, _ = service.has_next_or_previous_page()
    assert prev == False

def test_returns_previous_page_after_first_page(service):
    service.current_page = 2
    service.total_results = 66
    service.query_params["pageSize"] = 8
    service.total_news_in_buffer = 15
    service.user_pagesize = 5
    prev, _ = service.has_next_or_previous_page()
    assert prev == True

def test_returns_no_next_page_when_api_and_buffer_are_exhausted(service):
    service.current_page = 3
    service.total_results = 20
    service.query_params["pageSize"] = 8
    service.total_news_in_buffer = 15
    service.user_pagesize = 5
    _, next_page = service.has_next_or_previous_page()
    assert next_page == False

def test_returns_next_page_when_buffer_has_more_results(service):
    service.current_page = 1
    service.total_results = 8
    service.query_params["pageSize"] = 8
    service.total_news_in_buffer = 7
    service.user_pagesize = 5
    _, next_page = service.has_next_or_previous_page()
    assert next_page == True

def test_returns_next_page_when_api_has_more_results(service):
    service.current_page = 1
    service.total_results = 88
    service.query_params["pageSize"] = 8
    service.total_news_in_buffer = 5
    service.user_pagesize = 5
    _, next_page = service.has_next_or_previous_page()
    assert next_page == True

# test get_news_from_db

def test_load_news_from_db(service):
    service.db.get_news_from_db.return_value = ["a", "b", "c"]
    service.total_results = 0
    result = service.load_news_from_db()
    service.db.get_news_from_db.assert_called_once()
    assert service.total_results == len(result)
    assert result == ["a", "b", "c"]
    
# test execute_news_action

def test_execute_news_action_get_first_action(service):
    service.execute_news_action(1, ["A", "B", "C"])
    service.db.delete_saved_news.assert_called_once()

def test_execute_news_action_get_second_action(service):
    service.execute_news_action(2, ["A", "B", "C"])
    service.file_storage.export_to_json.assert_called_once_with(
        ["A", "B", "C"]
    )

def test_execute_news_action_get_third_action(service):
    service.execute_news_action(3, ["A", "B", "C"])
    service.file_storage.export_to_csv.assert_called_once_with(
        ["A", "B", "C"]
    )

# test set_translation_options

def test_set_translation_options_choose_first_translate_mode(service):
    translate_mode = 1
    service.user_pagesize = 3
    service.translate_mode = None
    service.set_translation_options(translate_mode, "uk")
    assert service.translate_mode == config.TRANSLATE_MODE[translate_mode][1]
    assert service.language == "uk"
    assert service.user_pagesize == config.TRANSLATE_MODE[translate_mode][0]
    assert service.query_params["pageSize"] == 8