from unittest.mock import Mock, call, patch

import pytest

from cli import exceptions
from cli.interface import Interface


@pytest.fixture
def interface():
    return Interface(
        display=Mock(),
        parser=Mock()
    )

# test ask_and_validate

@patch("builtins.input")
def test_ask_and_validate_returns_valid_input(mock_input, interface):
    mock_input.return_value = "1"
    def evaluate(user_input):
        return int(user_input)
    result = interface.ask_and_validate("enter number", evaluate)
    assert result == 1

@patch("builtins.input")
def test_ask_and_validate_catch_validation_error(mock_input, interface):
    
    mock_input.side_effect = ["s", "1"]

    interface.parser.category.side_effect = [
        exceptions.ValidationError("message"),
        1
    ]
    interface.show_error = Mock()
    result = interface.ask_and_validate(
        "enter number",
        interface.parser.category
    )
    interface.show_error.assert_called_once()
    interface.parser.category.assert_has_calls([
        call("s"),
        call("1")
    ])
    
    assert result == 1