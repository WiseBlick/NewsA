import logging
import re
from datetime import datetime

from cli import error
import config

class InputParser():
    """All methods of parsing user input"""

    def validate_numeric_choice(
        self, user_input: str, start: int, end: int
        ) -> int:
        """Validate numeric input within range"""
        try:
            choice = int(user_input)
        except (ValueError, TypeError):
            logging.warning(
                f"Validation failed: input '{user_input}' is not a number."
                )
            raise error.NotANumberError(user_input)
        if not start <= choice <= end:
            raise error.WrongRangeError(choice, start, end)
        return choice
    
    def category(self, user_input: str) -> str:
        """Return the category name based on validated user input"""
        choice = self.validate_numeric_choice(
            user_input, 1, len(config.CATEGORIES)
        )
        return config.CATEGORIES[choice - 1]
    
    def clean_query(self, text: str) -> str:
        """Clean the query string by removing unwanted characters and normalizing spaces"""
        
        cleared_text = " ".join(text.split())
        cleared_text = re.sub(r"[^a-zA-Z0-9а-яА-Я\s]", "", cleared_text)
        cleared_text = cleared_text.strip()
        if not cleared_text:
            raise error.EmptyKeywordError(text)
        return cleared_text
    
    def pagesize(self, user_input: str) -> int:
        """Check page size limit"""
        choice = self.validate_numeric_choice(
            user_input, 1, config.LIMIT_PAGESIZE
        )
        return choice
    
    def sorted_by(self, user_input: str) -> str:
        """Check if sorted_by choice is valid"""
        max_range = len(config.SORTED_BY) - 1
        choice_index = self.validate_numeric_choice(
            user_input, 0, max_range
        )
        chosen_key = config.SORTED_BY_LIST[choice_index]
        return chosen_key
    
    def country(self, user_input: str) -> tuple[str]:
        """Check if country choice is valid"""
        max_range = len(config.COUNTRIES) - 1
        choice_index = self.validate_numeric_choice(
            user_input, 0, max_range
        )
        country_data = config.COUNTRIES_LIST[choice_index]
        if self.check_blocked(country_data[1]):
            raise error.BlockedError(country_data[1], "country")
        return country_data
    
    def language(self, user_input: str) -> tuple[str]:
        """Check if language choice is valid"""
        max_range = len(config.LANGUAGES) - 1
        choice_index = self.validate_numeric_choice(
            user_input, 0, max_range
        )
        language_data = config.LANGUAGES_LIST[choice_index]
        if self.check_blocked(language_data[1]):
            raise error.BlockedError(language_data[1], "language")
        return language_data
    
    def date_range(self, user_input: str) -> tuple[str]:
        """Validate date range option"""
        max_range = len(config.DATA_RANGE) - 1
        choice_index = self.validate_numeric_choice(
            user_input, 0, max_range
        )
        return config.DATA_RANGE_LIST[choice_index]
    
    def date_from(self, date_str: str) -> str:
        """Validate and parse the 'from' date.
        Returns ISO 8601 string if valid, raises IncorrectDateFormatError
        otherwise.
        """
        try:
            date = datetime.fromisoformat(date_str)
            if date.date() >= datetime.today().date():
                raise error.InvalidDateRangeError(date_str)
                
            self.input_date_from = date

            if date.time() == datetime.min.time():
                return date.strftime("%Y-%m-%d")

            return date.strftime("%Y-%m-%dT%H:%M:%S")
        except (ValueError, TypeError):
            raise error.InvalidDateFormatError(date_str)
    
    def date_to(self, date_str: str):
        """Return parsed date if valid, else False"""
        try:
            date = datetime.fromisoformat(date_str)
            if not self.input_date_from:
                raise error.ScenarioError("No 'From' Date")

            if date < self.input_date_from:
                raise error.InvalidDateRangeError(date_str)
    
            if date.time() == datetime.min.time():
                return date.strftime("%Y-%m-%d")
            
            return date.strftime("%Y-%m-%dT%H:%M:%S")
        except (ValueError, TypeError):
            raise error.InvalidDateFormatError(date_str)
    
    def delete_news(self, user_input: str) -> int:
        """Validate delete option (1 or 4)"""
        choice = self.validate_numeric_choice(
            user_input, 1, 4
        )
        return choice

    def translate(self, user_input: str) -> list[str]:
        """Validate translate mode (1 or 2)"""
        max_range = len(config.TRANSLATE_MODE)
        choice = self.validate_numeric_choice(
            user_input, 1, max_range
        )
        return choice
    
    def check_blocked(self, country):
        """Check if country is blocked"""
        return "[BLOCKED]" in country