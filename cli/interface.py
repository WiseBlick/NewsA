from collections.abc import Callable
from datetime import datetime
from typing import Any

from backend.input_parser import InputParser
from cli import exceptions

from .info_display import InfoDisplay


class Interface:

    def __init__(
        self,
        display=None,
        parser=None
    ):
        self.display = display or InfoDisplay()
        self.parser = parser or InputParser()

    def ask_and_validate(
            self, prompt_text: str, parser_name: Callable[[str], Any]
    ) -> Any:
        """
        Prompt user for input, validate with parser, 
        and handle errors until valid input is provided.
        """
        while True:
            user_input = input(prompt_text).strip()
            try:
                valid_input = parser_name(user_input)
            except exceptions.ValidationError as e:
                self.show_error(e)
                continue
            
            return valid_input

    def ask_category(self) -> str:
        """Ask the category number from the user"""
        self.display.categories()
        category = self.ask_and_validate(
            "Enter a chosen category number: ",
            self.parser.category
            )
        print(f"You selected: {category.capitalize()}\n")
        return category
    
    def ask_keyword(self) -> str:
        """Prompt the user to enter search keywords."""
        self.display.keyword()
        keyword = self.ask_and_validate(
            "Enter what you search:",
            self.parser.clean_query
            )
        print(f"You entered: {keyword}\n")
        return keyword

    def ask_pagesize(self) -> int:
        """Ask the page size from the user"""
        self.display.pagesize()
        pagesize = self.ask_and_validate(
            "Enter a number between 1 and 100: ",
            self.parser.pagesize
            )
        print(f"You entered: {pagesize}\n")
        return pagesize

    def ask_sorted_by(self) -> str:
        """Ask the user to choose a sorting option"""
        self.display.sorted_by()
        sorted_by = self.ask_and_validate(
            "Enter an option number: ",
            self.parser.sorted_by
            )      
        print(f"You selected: {sorted_by.name}\n")
        return sorted_by.code
          
    def ask_country(self) -> str:
        """Ask the country number from the user"""
        self.display.countries()
        country = self.ask_and_validate(
            "Enter a chosen country number: ",
            self.parser.country
            )
        print(f"You selected: {country.name}\n")
        return country.code

    def ask_language(self) -> str:
        """Prompt the user to select a language."""
        self.display.languages()
        language = self.ask_and_validate(
            "Enter a chosen language number: ",
            self.parser.language
            )
        print(f"You selected: {language.name}\n")
        return language.code

    def ask_date_range(self) -> str | int:
        """Prompt the user to select a time period option."""
        self.display.date_range()
        date_ranges = self.ask_and_validate(
            "Enter an option number: ",
            self.parser.date_range
            )
        print(f"You selected: {date_ranges.name}")
        return date_ranges.code

    def ask_date_from(self) -> datetime:
        """Prompt the user to enter a valid 'from' date for the news search"""
        self.display.date_from()
        date_from = self.ask_and_validate(
            "Enter 'from' date: ",
            self.parser.date_from
            )
        return date_from
    
    def ask_date_to(self, date_from: datetime) -> datetime | str:
        """Prompt the user to enter a valid 'to' date for the news search"""
        self.display.date_to()
        date_to = self.ask_and_validate(
            "Enter 'to' date: ",
            lambda user_input: self.parser._parse_date_to(
                user_input, date_from
            )
        )
        return date_to
    
    def get_navigation_input(self, prev_page: bool, next_page: bool) -> str:
        """
        Ask the user whether to go forward, backward, or exit news browsing
        """
        self.display.navigation(prev_page, next_page)
        direction = self.ask_and_validate(
            "Enter a chosen option: ",
            lambda user_input: self.parser.navigation(
                user_input, prev_page, next_page
            )
        )
        return direction
    
    def ask_news_action(self) -> int:
        """Asks the user whether to delete all news?"""
        self.display.all_actions()
        choice = self.ask_and_validate(
            "Enter your answer: ",
            self.parser.choice_action
            )
        return choice

    def ask_translate_mode(self) -> int:
        """Ask user what translete"""
        self.display.translate()
        choice = self.ask_and_validate(
            "Enter your choice: ",
            self.parser.translate
            )
        return choice
    
    def show_error(self, e: Any) -> None:
        print()
        print(f"[!] {e}")
        print()