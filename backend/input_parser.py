import re
from datetime import datetime

import config
from cli import error
from models import QueryParams


class InputParser():
    """All methods of parsing user input"""

    def validate_choice(
        self, user_input: str, start: int, end: int
        ) -> int:
        """
        Validate numeric user input and ensure it falls within the given range.
        """
        try:
            choice = int(user_input)
        except ValueError:
            raise error.NotANumberError()
        
        if not start <= choice <= end:
            raise error.WrongRangeError(start, end)
        return choice
    
    def category(self, user_input: str) -> str:
        """Return the category name based on validated user input"""
        choice = self.validate_choice(
            user_input, 1, len(config.CATEGORIES)
        )
        return config.CATEGORIES[choice - 1]
    
    def clean_query(self, text: str) -> str:
        """Clean the query string by removing unwanted characters and normalizing spaces"""
        
        cleared_text = " ".join(text.split())
        cleared_text = re.sub(r"[^a-zA-Z0-9а-яА-Я\s]", "", cleared_text)
        cleared_text = cleared_text.strip()
        if not cleared_text:
            raise error.EmptyKeywordError()
        return cleared_text
    
    def pagesize(self, user_input: str) -> int:
        """Check page size limit"""
        choice = self.validate_choice(
            user_input, 1, config.LIMIT_PAGESIZE
        )
        return choice
    
    def sorted_by(self, user_input: str) -> str:
        """Check if sorted_by choice is valid"""
        max_range = len(config.SORTED_BY) - 1
        choice_index = self.validate_choice(
            user_input, 0, max_range
        )
        chosen_key = config.SORTED_BY_LIST[choice_index]
        return chosen_key
    
    def country(self, user_input: str) -> tuple[str, str]:
        """
        Validate user's country choice, check if blocked, 
        and return country data.
        """
        max_range = len(config.COUNTRIES) - 1
        choice_index = self.validate_choice(
            user_input, 0, max_range
        )
        country_data = config.COUNTRIES_LIST[choice_index]
        self.check_blocked(country_data[1], "country")
        return country_data
    
    def language(self, user_input: str) -> tuple[str, str]:
        """Check if language choice is valid"""
        max_range = len(config.LANGUAGES) - 1
        choice_index = self.validate_choice(
            user_input, 0, max_range
        )
        language_data = config.LANGUAGES_LIST[choice_index]
        self.check_blocked(language_data[1], "language")
        return language_data
    
    def date_range(self, user_input: str) -> tuple[str | int, str]:
        """Validate date range option"""
        max_range = len(config.DATA_RANGE) - 1
        choice_index = self.validate_choice(
            user_input, 0, max_range
        )
        return config.DATA_RANGE_LIST[choice_index]
    
    def date_from(self, user_input: str) -> str:
        """Validate and parse the 'from' date."""
        formatted_date = self.parse_iso_date(user_input)
        if formatted_date.date() >= datetime.today().date():
            raise error.InvalidDateRangeError()
        return formatted_date
    
    def _parse_date_to(
            self, user_input: str, date_from: str
    ) -> datetime | str:
        if user_input == config.EDIT_FROM:
            return config.EDIT_FROM
        return self.date_to(user_input, date_from)
    
    def date_to(self, user_input: str, date_from: str) -> datetime | str:
        """Return parsed date if valid, else False"""
        formatted_date = self.parse_iso_date(user_input)
        if formatted_date < date_from:
            raise error.InvalidDateRangeError()
        return formatted_date

    def parse_iso_date(self, user_input: str) -> datetime:
        """Parse an ISO 8601 date string into a datetime object."""
        try:
            user_input = user_input.strip()
            return datetime.fromisoformat(user_input)
        except (ValueError, TypeError):
            raise error.InvalidDateFormatError()
    
    def delete_news(self, user_input: str) -> int:
        """Validate delete option (1 or 4)"""
        choice = self.validate_choice(
            user_input, 1, 4
        )
        return choice

    def translate(self, user_input: str) -> int:
        """Validate translate mode (1 or 2)"""
        choice = self.validate_choice(
            user_input, 1, len(config.TRANSLATE_MODE)
        )
        return choice
    
    def check_blocked(self, option: str, parameter_name: str) -> None:
        """Check if country is blocked"""
        if "[BLOCKED]" in option:
            raise error.BlockedError(option, parameter_name)
        return

    def navigation(
              self, user_input: str,
              prev_page: bool,
              next_page: bool
    ) -> str:

        if user_input == "p" and prev_page:
            return user_input
        elif user_input == "n" and next_page:
            return user_input
        elif user_input == "q" or user_input == "s":
            return user_input
        else:
            raise error.InvalidOptionError
        