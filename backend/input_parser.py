import re
from datetime import datetime, timezone

import config
from cli import exceptions
from models import Option


class InputParser:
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
            raise exceptions.NotANumberError()
        
        if not start <= choice <= end:
            raise exceptions.WrongRangeError(start, end)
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
            raise exceptions.EmptyKeywordError()
        return cleared_text
    
    def pagesize(self, user_input: str) -> int:
        """Check page size limit"""
        choice = self.validate_choice(
            user_input, 1, config.LIMIT_PAGESIZE
        )
        return choice
    
    def sorted_by(self, user_input: str) -> Option:
        """Check if sorted_by choice is valid"""
        choice_index = self.validate_choice(
            user_input, 0, len(config.SORTED_BY) - 1
        )
        chosen_key = config.SORTED_BY[choice_index]
        return chosen_key
    
    def country(self, user_input: str) -> Option:
        """
        Validate user's country choice, check if blocked, 
        and return country data.
        """
        choice_index = self.validate_choice(
            user_input, 0, len(config.COUNTRIES) - 1
        )
        country_data = config.COUNTRIES[choice_index]
        self.check_blocked(country_data, "country")
        return country_data
    
    def language(self, user_input: str) -> Option:
        """Check if language choice is valid"""
        choice_index = self.validate_choice(
            user_input, 0, len(config.LANGUAGES) - 1
        )
        language_data = config.LANGUAGES[choice_index]
        self.check_blocked(language_data, "language")
        return language_data
    
    def date_range(self, user_input: str) -> Option:
        """Validate date range option"""
        choice_index = self.validate_choice(
            user_input, 0, len(config.DATA_RANGES) - 1
        )
        return config.DATA_RANGES[choice_index]
    
    def date_from(self, user_input: str) -> datetime:
        """Validate and parse the 'from' date."""
        formatted_date = self.parse_iso_date(user_input)
        if formatted_date.date() >= datetime.now(timezone.utc).date():
            raise exceptions.InvalidDateRangeError()
        return formatted_date
    
    def _parse_date_to(
            self, user_input: str, date_from: datetime
    ) -> datetime | str:
        if user_input == config.EDIT_FROM:
            return config.EDIT_FROM
        return self.date_to(user_input, date_from)
    
    def date_to(self, user_input: str, date_from: datetime) -> datetime:
        """Return parsed date if valid, else False"""
        formatted_date = self.parse_iso_date(user_input)
        if formatted_date < date_from:
            raise exceptions.InvalidDateRangeError()
        return formatted_date

    def parse_iso_date(self, user_input: str) -> datetime:
        """Parse an ISO 8601 date string into a datetime object."""
        try:
            user_input = user_input.strip()
            return (
                datetime.fromisoformat(user_input).replace(tzinfo=timezone.utc)
            )
        except (ValueError, TypeError):
            raise exceptions.InvalidDateFormatError()
    
    def choice_action(self, user_input: str) -> int:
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
    
    def check_blocked(self, option: Option, parameter_name: str) -> None:
        """Check if country is blocked"""
        if option.blocked:
            raise exceptions.BlockedError(option.name, parameter_name)

    def navigation(
              self, user_input: str,
              prev_page: bool,
              next_page: bool
    ) -> str:

        is_page_command = (
            (user_input == config.CMD_PREV and prev_page)
            or
            (user_input == config.CMD_NEXT and next_page)
        )

        is_menu_command = user_input in (
            config.CMD_BACK,
            config.CMD_SAVE,
        )

        if is_page_command or is_menu_command:
            return user_input
        else:
            raise exceptions.InvalidOptionError
        