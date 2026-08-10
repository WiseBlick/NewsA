from unittest.mock import Mock, patch

import pytest
import requests

import config
from backend.api_client import NewsAPI
from cli import exceptions


@pytest.fixture
def api():
    return NewsAPI()

# test fetch_news_by_params

@patch("backend.api_client.requests.get")
def test_fetch_news_by_params_return_dict(mock_requests, api):
    api_params = {
        "from": "26-06-10",
        "to": "26-07-26",
        "endpoint": "top_news"
    }
    response_dict = {
        "articles": [
            {"title": "Test news"}
        ]
    }
    mock_response = Mock()
    mock_requests.return_value = mock_response
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = response_dict
    api._convert_to_api_params_keys = Mock(return_value=api_params)
    result = api.fetch_news_by_params(config.ENDPOINTS["top_news"], api_params)
    api._convert_to_api_params_keys.assert_called_once_with(api_params)
    assert result == response_dict

@patch("backend.api_client.requests.get")
def test_fetch_news_by_params_raise_timeout(mock_requests, api):
    api_params = {
        "from": "26-06-10",
        "to": "26-07-26",
        "endpoint": "top_news"
    }
    mock_requests.side_effect = requests.exceptions.Timeout()
    with pytest.raises(exceptions.NetworkError):
        api.fetch_news_by_params(config.ENDPOINTS["top_news"], api_params)

@patch("backend.api_client.requests.get")
def test_fetch_news_by_params_raise_connction_error(mock_requests, api):
    api_params = {
        "from": "26-06-10",
        "to": "26-07-26",
        "endpoint": "top_news"
    }
    mock_requests.side_effect = requests.exceptions.ConnectionError()
    with pytest.raises(exceptions.NetworkError):
        api.fetch_news_by_params(config.ENDPOINTS["top_news"], api_params)

@patch("backend.api_client.requests.get")
def test_fetch_news_by_params_raise_api_error(mock_requests, api):
    api_params = {
        "from": "26-06-10",
        "to": "26-07-26",
        "endpoint": "top_news"
    }
    mock_response = Mock()
    mock_requests.return_value = mock_response
    mock_response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError()
    )
    api._convert_to_api_params_keys = Mock(return_value=api_params)
    with pytest.raises(exceptions.APIError):
        api.fetch_news_by_params(config.ENDPOINTS["top_news"], api_params)

@patch("backend.api_client.requests.get")
def test_fetch_news_by_params_raise_response_format_error(mock_requests, api):
    api_params = {
        "from": "26-06-10",
        "to": "26-07-26",
        "endpoint": "top_news"
    }
    mock_response = Mock()
    mock_requests.return_value = mock_response
    mock_response.json.side_effect = requests.exceptions.JSONDecodeError(
                "Invalid JSON",
                "",
                0
            )
    api._convert_to_api_params_keys = Mock(return_value=api_params)
    with pytest.raises(exceptions.ResponseFormatError):
        api.fetch_news_by_params(config.ENDPOINTS["top_news"], api_params)

        
# test _convert_to_api_params_keys

def test_convert_to_api_params_keys_return_converted_params(api):
    query_params = {
        "from_date": "26-06-10",
        "to_date": "26-07-26",
        "endpoint": "top_news"
    }
    result = api._convert_to_api_params_keys(query_params)
    assert result == {
        "from": "26-06-10",
        "to": "26-07-26",
        "endpoint": "top_news"
    }

def test_convert_to_api_params_keys_return_the_same_dict(api):
    query_params = {
        "language": "en",
        "page": 3,
        "endpoint": "top_news"
    }
    result = api._convert_to_api_params_keys(query_params)
    assert result == {
        "language": "en",
        "page": 3,
        "endpoint": "top_news"
    }
    


