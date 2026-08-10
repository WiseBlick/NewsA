import csv
import json
from datetime import datetime, timedelta, timezone
from unittest.mock import ANY, Mock, patch

import pytest

import config
from cli import exceptions
from models import NewsArticle
from storage.file_storage import FileStorage


@pytest.fixture
def file_storage():
    return FileStorage()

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
def sample_daily_stats():
    return {
        "query_count": 56,
        "date": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(),
        "chars_count": 45500
    }

# test FileStorage init
def test_file_storage_initializes_daily_stats(file_storage):
    assert "query_count" in file_storage.daily_stats
    assert "date" in file_storage.daily_stats
    assert "chars_count" in file_storage.daily_stats

# test is_full_limit_query

def test_is_full_limit_query_return_false_if_within_limit(file_storage):
    file_storage.daily_stats = {
        "query_count": 20,
        "date": "2026-07-28",
        "chars_count": 0
    }
    result = file_storage.is_full_limit_query()
    assert result == False

def test_is_full_limit_query_returtn_true_if_limit_exceeded(file_storage):
    file_storage.daily_stats = {
        "query_count": 100,
        "date": "2026-07-28",
        "chars_count": 0
    }
    result = file_storage.is_full_limit_query()
    assert result == True

# test is_full_limit_translator

def test_is_full_limit_translator_return_false_if_within_limit(file_storage):
    file_storage.daily_stats = {
        "query_count": 56,
        "date": "2026-07-28",
        "chars_count": 569
    }
    result = file_storage.is_full_limit_translator()
    assert result == False

def test_is_full_limit_translator_returtn_true_if_limit_exceeded(
        file_storage, sample_daily_stats
):
    file_storage.daily_stats = sample_daily_stats
    result = file_storage.is_full_limit_translator()
    assert result == True

# test save_to_json_file

def test_save_to_json_file_creates_json_file(
        file_storage, tmp_path, sample_daily_stats
):
    file_path = tmp_path / "new_folder" / "file.json"
    result = file_storage.save_to_json_file(
        file_path,
        sample_daily_stats,
        "log_good",
        "log_error"
    )
    assert result is True
    assert file_path.exists()
    with open(file_path, "r", encoding="utf-8") as f:
        saved_data = json.load(f)
    assert saved_data == sample_daily_stats

@patch("storage.file_storage.open")
def test_save_to_json_file_returns_false_on_error(
    mock_open, file_storage, tmp_path, sample_daily_stats
):
    file_path = tmp_path / "new_folder" / "file.json"
    mock_open.side_effect = OSError("error")
    result = file_storage.save_to_json_file(
        file_path,
        sample_daily_stats,
        "log_good",
        "log_error"
    )  
    assert result == False

# test export_to_json

def test_export_to_json_no_file_name(file_storage, sample_news):
    file_storage.save_to_json_file = Mock(return_value=True)
    file_storage.export_to_json(sample_news)
    file_storage.save_to_json_file.assert_called_once_with(
        config.JSON_EXPORT_FILE_NAME,
        ANY,
        "News is save in file",
        "Error: Failed to save news in file"
    )
    args, _ = file_storage.save_to_json_file.call_args
    assert args[1][0]["category"] == "health"
    assert args[1][0]["description"] == "description"

def test_export_to_json_with_file_name(file_storage, sample_news):
    file_storage.save_to_json_file = Mock(return_value=True)
    file_storage.export_to_json(sample_news, "filename")
    args, _ = file_storage.save_to_json_file.call_args
    assert args[0] == "filename"
    assert args[1][0]["title"] == "title"

def test_export_to_json_raise_export_error(file_storage, sample_news):
    file_storage.save_to_json_file = Mock(
        side_effect=exceptions.ExportError("Export failed!")
    )
    with pytest.raises(exceptions.ExportError):
        file_storage.export_to_json(sample_news, "filename")

# test get_data_from_file

def test_get_data_from_file_no_such_file(
    file_storage, tmp_path
):
    file_path = tmp_path / "new_folder" / "file.json"
    result = file_storage.get_data_from_file(file_path)
    assert result == {}
    assert not file_path.exists()

def test_get_data_from_file_return_file(
    file_storage, tmp_path, sample_daily_stats
):
    file_path = tmp_path / "file.json"
    file_path.write_text(
    json.dumps(
        sample_daily_stats,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)
    result = file_storage.get_data_from_file(file_path)
    assert result == sample_daily_stats

def test_get_data_from_file_if_empty_file(file_storage, tmp_path):
    file_path = tmp_path / "empty.json"
    file_path.touch()

    result = file_storage.get_data_from_file(file_path)

    assert result == {}

@patch("storage.file_storage.json.loads")
def test_get_data_from_file_return_empty_dict_if_error(
    mock_json_loads, tmp_path, file_storage
):
    file_path = tmp_path / "file.json"
    file_path.write_text(
        "{invalid json}",
        encoding="utf-8"
    )
    mock_json_loads.side_effect = json.JSONDecodeError(
        "Bad json",
        "",
        0
    )
    result = file_storage.get_data_from_file(file_path)
    assert result == {}

# test save_daily_stats_count

def test_save_daily_stats_count_saves_by_default(
    file_storage
):
    sample_daily_stats = {
            "query_count": 56,
            "date": "2026-07-28",
            "chars_count": 0
        }
    file_storage.get_data_from_file = Mock(return_value=sample_daily_stats)
    file_storage.update_daily_stat = Mock(return_value=sample_daily_stats)
    file_storage.save_to_json_file = Mock(return_value=True)
    result = file_storage.save_daily_stats_count("query_count", 1)
    file_storage.get_data_from_file.assert_called_once_with(
        file_name=config.FILE_DAILY_STATS
    )
    file_storage.update_daily_stat.assert_called_once_with(
        sample_daily_stats,
        "query_count",
        1
    )
    file_storage.save_to_json_file.assert_called_once_with(
        config.FILE_DAILY_STATS,
        sample_daily_stats,
        "Query count saved (total=56, date=2026-07-28)",
        "Error: Query count is not saved!"
    )
    assert file_storage.daily_stats == sample_daily_stats
    assert result == True

def test_save_daily_stats_count_without_saving_to_file(
    file_storage, sample_daily_stats
):
    file_storage.get_data_from_file = Mock(return_value=sample_daily_stats)
    file_storage.update_daily_stat = Mock(return_value=sample_daily_stats)
    file_storage.save_to_json_file = Mock(return_value=True)
    result = file_storage.save_daily_stats_count("query_count", 0, save=False)
    file_storage.get_data_from_file.assert_called_once_with(
        file_name=config.FILE_DAILY_STATS
    )
    file_storage.update_daily_stat.assert_called_once_with(
            sample_daily_stats,
            "query_count",
            0
        )
    file_storage.save_to_json_file.assert_not_called()
    assert file_storage.daily_stats == sample_daily_stats
    assert result == True

# test update_daily_stat 

def test_update_daily_stat_when_is_not_today(
    file_storage, sample_daily_stats
):
    result = file_storage.update_daily_stat(
        sample_daily_stats, "query_caunt", 1
    )
    assert result["query_caunt"] == 1
    assert result["chars_count"] == 0
    assert result["date"] == (
        datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    )


def test_update_daily_stat_when_is_today(file_storage):
    daily_stats = {
        "query_count": 20,
        "date": datetime.now(timezone.utc).isoformat(),
        "chars_count": 0
    }
    result = file_storage.update_daily_stat(
        daily_stats, "query_caunt", 1
    )
    daily_stats["query_caunt"] = 21
    daily_stats["chars_count"] = 0
    
    assert result == daily_stats

# test export_to_csv

def test_export_to_csv_check_saving(file_storage, tmp_path, sample_news):
    file_path = tmp_path / "file.csv"
    file_storage.export_to_csv(sample_news, file_path)
    with open(file_path, "r", encoding="utf-8-sig") as file:
        reader = csv.DictReader(
            file,
            delimiter=";"
        )
        rows = list(reader)

    assert rows[0]["title"] == "title"
    assert rows[0]["category"] == "health"
    assert reader.fieldnames == config.FIELDNAMES

@patch("storage.file_storage.open")
def test_export_to_csv_raise_export_error(
    mock_open,
    file_storage,
    tmp_path,
    sample_news
):
    file_path = tmp_path / "file.csv"
    mock_open.side_effect = PermissionError("No permission")
    with pytest.raises(exceptions.ExportError):
        file_storage.export_to_csv(sample_news, file_path)