__version__ = "1.0.0"
import logging
import sqlite3
import sys
from collections.abc import Callable
from typing import Any

import config
from backend.service import NewsService
from cli import exceptions
from cli.info_display import InfoDisplay
from cli.interface import Interface
from models import NewsArticle

logger = logging.getLogger(__name__)


class CliApp:
    """
    Command-line application for fetching, translating,
    storing, and displaying news articles.
    """
    def __init__(
        self,
        service=None,
        display=None,
        interface=None
    ):
        self.display = display or InfoDisplay()
        self.service = service or NewsService()
        self.interface = interface or Interface()

        
    def navigate_news_pages(self) -> None:
        """
        Interactive loop for navigating, displaying, and saving news results.
        """
        navigation_command: str | None = None
        news = {}
        while True:
            try:
                news = self.service.get_news(navigation_command)
            except exceptions.ResponseError as e:
                if isinstance(e, exceptions.StatusResponseError):
                    logger.warning(
                        "NewsAPI error: status=%s code=%s message=%s",
                        e.status, e.code, e.api_message,
                    )
                else:
                    logger.warning(
                        "Translation error: %s",
                        e.details
                    )
                print(e)
                return
            except exceptions.TranslationError as e:
                logger.warning("e. Response: %s", e.details)
                print(e)
                return
            
            self.display_news(news)
            prev_page, next_page = self.service.has_next_or_previous_page()
            navigation_command = self.interface.get_navigation_input(
                prev_page, next_page
            )
            if navigation_command == config.CMD_BACK:
                break
            if navigation_command == config.CMD_SAVE:
                self._handle_save_news()
                break

    def _handle_save_news(self) -> None:
        """Save news to database and log results."""
        news_summary = self.service.save_news_to_db()
        print(f"Successfully saved news: {news_summary.get('added_news')}")

        if news_summary["skipped_news"] > 0:
            print(f"Skipped news: {news_summary.get('skipped_news')}")
        logger.info("Saved: %s; Skipped: %s",
            news_summary.get('added_news'),
            news_summary.get('skipped_news')
        )

    def display_news(
            self, news: list[NewsArticle],
            display_stats: bool = True
    ) -> None:
        """
        Display formatted news articles with localized labels 
        and optional statistics.
        """
        lang = self.display.get_localized_labels(self.service.language)
        for value in news:
            if value.category:
                print(f"==== {value.category.capitalize()} ====")
            print(f"{value.source_name} | {lang['author']}: {value.author}"
                f"| {lang['published_at']}: {value.published_at}"
            )
            print(f"\n--- {value.title} ---\n")
            print(f"{lang['description']}: {value.description}")
            print(f"+{value.count_char} {lang['count_char']}")
            print(f"{lang['url']}: {value.url}")
            print(f"{lang['image_url']}: {value.image_url}")
            print("-" * 100)

        print(f"Found {self.service.total_results} news, "
              f"displaying {len(news)} articles\n")
        
        if display_stats:
            self.display_stats()

    def display_stats(self) -> None:
        """Display statistics about the current page and buffer usage."""
        separator = "-" * 50
        print(separator)
        print(
            f"Current page: {self.service.current_page} / "
            f"{self.service.total_pages_in_buffer}"
        )
        print(separator)
        print(
            f"Compensated total pages: {self.service.compensated_total_pages}"
        )
        print(f"Total news loaded: {self.service.total_news_in_buffer}")
        daily_stats = self.service.get_daily_stats()
        logger.info(
            "Query statistics: "
            "Total queries = %s; MyMemory chars used = %s; Date = %s;",
            daily_stats.get("query_count"),
            daily_stats.get("chars_count"),
            daily_stats.get("date")
        )

    def display_menu(self) -> None:
        """
        Display the main menu with available scenarios for news retrieval.
        """
        print("="*21)
        print("      NewsA CLI")
        print("="*21)

        options = [
            "[1] Show random articles",
            "[2] Top news",
            "[3] Search in top news by keyword",
            "[4] Search in all news by keyword",
            "[5] Search in top news by keyword (auto‑translated to Ukrainian)",
            "[6] View saved articles",
            "[7] About project",
            "[8] Version",
            "",
            "[0] Exit"
        ]

        for option in options:
            print(option)
        print()

    def run_cli(self) -> None:
        """
        Main loop: display menu, prompt user input, and run selected scenario.
        """
        errors = config.validate_settings()

        if errors:
            for error in errors:
                print(error)
            return

        while True:
            self.display_menu()
            input_command = input("Enter a scenario number: ")

            if input_command == "0":
                break

            scenario = self.get_scenarios(input_command)
            if scenario:
                name, func = scenario
                logger.info(
                    "START scenario [%s]: %s",
                    input_command,
                    name
                )
                func()
                logger.info(
                    "END scenario [%s]: %s",
                    input_command,
                    name
                )
            else:
                print(
                    "❌ Invalid choice. Please enter a valid scenario number."
                )

    def get_scenarios(self, input_command: str) -> tuple[str, Callable] | None:

        scenarios = {
                    "1": ("Random news", self.run_random_news_scenario),
                    "2": ("Top news by category", self.run_top_news),
                    "3": ("Top news by keyword", self.run_keyword_top_news),
                    "4": ("All news by keyword", self.run_everything_news),
                    "5": ("Translated top news", self.run_translated_top_news),
                    "6": ("Saved news", self.show_news_from_db),
                    "7": ("About project", self.display.about_project),
                    "8": ("Version", self.version)
                }
        return scenarios.get(input_command)

    def version(self):
        """Show version of project"""
        print(f"\nVersion: {__version__}\n")
        
    def run_random_news_scenario(self) -> None:
        """Run scenario for fetching and displaying random news articles."""
        try:
            self.service.check_usage_limits()
        except exceptions.LimitQueryError as e:
            logger.warning(e)
            print(e)
            return
        news = self.service.fetch_random_news()
        logger.info("Completed fetch_random_news method.")
        self.display_news(news, display_stats=False)
        logger.info(
            "Normalized and displayed %s articles.",
            len(news)
        ) 

    def run_top_news(self) -> None:
        """Run scenario for fetching top news."""
        try:
            self.service.check_usage_limits()
        except exceptions.LimitQueryError as e:
            logger.warning(e)
            print(e)
            return
        category = self.interface.ask_category()
        pagesize = self.interface.ask_pagesize()
        country = self.interface.ask_country()
        query_options = {
            "endpoint": "top_news",
            "category": category,
            "pageSize": pagesize,
            "country": country
        }
        try:
            self.service.create_query(**query_options)
        except ValueError as e:
            print(e)
            logger.warning(e)
        logger.info(
            "Query created successfully with options: %s",
            query_options
        )
        self.navigate_news_pages()

    def run_keyword_top_news(self) -> None:
        """Run scenario for fetching top news by keyword."""
        try:
            self.service.check_usage_limits()
        except exceptions.LimitQueryError as e:
            logger.warning(e)
            print(e)
            return
        keyword = self.interface.ask_keyword()
        category = self.interface.ask_category()
        pagesize = self.interface.ask_pagesize()
        country = self.interface.ask_country()
        query_options = {
            "endpoint": "top_news",
            "q": keyword,
            "category": category,
            "pageSize": pagesize,
            "country": country
        }
        self.service.create_query(**query_options)
        logger.info(
            "Query created successfully with options: %s",
            query_options
        )
        self.navigate_news_pages()
    
    def run_everything_news(self):
        """Run scenario to fetch all news articles by keyword"""
        try:
            self.service.check_usage_limits()
        except exceptions.LimitQueryError as e:
            logger.info(e)
            print(e)
            return
        keyword = self.interface.ask_keyword()
        language = self.interface.ask_language()
        pagesize = self.interface.ask_pagesize()
        sorted_by = self.interface.ask_sorted_by()
        from_to = self.interface.ask_date_range()
        query_options = {
            "endpoint": "everything",
            "q": keyword,
            "language": language,
            "pageSize": pagesize,
            "sortBy": sorted_by,
            "date_range_selection": from_to
        }
        if from_to == config.DATE_RANGE_CUSTOM:
            query_options = self.ask_date_from_and_to(query_options)

        self.service.create_query(**query_options)
        logger.info(
            "Query created successfully with options: %s",
            query_options
        )
        self.navigate_news_pages()

    def show_news_from_db(self) -> None:
        """
        Display saved news from the database 
        and provide options to delete or export them.
        """
        news = self.service.load_news_from_db()
        if not news:
            print("No saved news found in the database.")
            logger.info("No saved news found.")
            return
        self.display_news(news, display_stats=False)

        logger.info(
            "Retrieved %s saved news from database.",
            len(news)
        )
        
        choice = self.interface.ask_news_action()
        if choice == 4:
            return
        self.handle_news_action(choice, news)
    
    def run_translated_top_news(self) -> None:
        """Run scenario for fetching top news with translation support."""

        try:
            self.service.check_usage_limits(translator=True)
        except (exceptions.LimitQueryError, exceptions.LimitTranslatorError) as e:
            logger.info(e)
            print(e)
            return
        translate = self.interface.ask_translate_mode()
        keyword = self.interface.ask_keyword()
        sorted_by = self.interface.ask_sorted_by()
        from_to = self.interface.ask_date_range()
        query_options = {
            "endpoint": "everything",
            "q": keyword,
            "language": "en",
            "sortBy": sorted_by,
            "date_range_selection": from_to,
        }
        if from_to == config.DATE_RANGE_CUSTOM:
            query_options = self.ask_date_from_and_to(query_options)
            
        self.service.create_query(**query_options)
        logger.info(
            "Successfully created query with options: %s",
            query_options
        )
        self.service.set_translation_options(translate, "uk")
        self.navigate_news_pages()

    def handle_news_action(self, choice: int, news: list[NewsArticle]) -> None:
        """Handle the user's selected action for saved news."""
        message, log_message = self.display.news_action(
            choice, 
            self.service.total_results
        )
        try:
            self.service.execute_news_action(choice, news)
            print(message)
            logger.info(log_message)
            return
        except exceptions.ExportError as e:
            print(str(e))
            logger.warning(
                "Failed to export news in file: %s",
                e.details
            )
        except sqlite3.Error as e:
            print("Failed to delete all saved news")
            logger.warning("Error deleting saved news: %s", e)
        return
    
    def ask_date_from_and_to(
            self, query_options: dict[str, Any]
    ) -> dict[str, Any]:
        while True:
            date_from = self.interface.ask_date_from()
            date_to = self.interface.ask_date_to(date_from)
            if date_to == config.EDIT_FROM:
                continue
            query_options["from_date"] = self.service.format_date(date_from)
            query_options["to_date"] = self.service.format_date(date_to)
            return query_options
        
if __name__ == "__main__":
    config.AppLogger.setup()
    sys.excepthook = config.AppLogger.log_uncaught_exceptions

    cli = CliApp()
    cli.run_cli()
        
        