import sys
import logging

from config import AppLogger
from models import NewsArticle
from backend.service import NewsService
from cli import error
from cli.interface import Interface
from db.database import NewsStorage
from translation.translator_service import TranslatorService


class CliApp:
    """
    Command-line application for fetching, translating,
    storing, and displaying news articles.
    """

    def __init__(self):
        self.translator = TranslatorService()
        self.service = NewsService(self.translator)
        self.db = NewsStorage(self.service)
        self.interface = Interface(self.service)
        
    def navigate_news_pages(self, language: str = "en") -> None:
        """
        Interactive loop for navigating, displaying, and saving news results.
        """
        navigation_command: str | None = None
        news = {}
        while True:
            try:
                news = self.service.get_news(navigation_command)
            except error.StatusResponseError as e:
                logging.warning(e)
            if not news: 
                print("We couldn’t find any news for your query. "
                      "Try refining your search terms.")
                break
            news = self.service.normalize_articles(news)
            self.display_news(news, language=language)
            
            navigation_command = self.interface.get_navigation_input()
            if navigation_command == "exit":
                break
            if navigation_command == "save":
                self._handle_save_news()
                break

    def _handle_save_news(self) -> None:
        """Save news to database and log results."""
        # тут треба перекинути в service
        added_news, skipped_news = self.db.save_news()
        print(f"Successfully saved news: {added_news}")

        if skipped_news > 0:
            print(f"Skipped news: {skipped_news}")

    def display_news(
            self, news: list[NewsArticle], display_stats: bool = True, language: str = "en"
    ) -> None:
        """
        Display formatted news articles with localized labels 
        and optional statistics.
        """

        lang = self.interface.display.get_localized_labels(language)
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
        """Display statistics about the current page and cache usage."""

        separator = "-" * 50
        print(separator)
        print(
            f"Current page: {self.service.current_page} / "
            f"{self.service.total_pages}"
        )
        print(separator)
        print(
            f"Compensated total pages: {self.service.compensated_total_pages}"
        )
        print(f"Total news in cache: {self.service.total_news_in_cache}")

        logging.info(
            "Query statistics: "
            f"Total queries = "
            f"{self.service.cache.daily_stats['query_count']}, "
            f"MyMemory chars used = "
            f"{self.service.cache.daily_stats['chars_count']}, "
            f"Date = {self.service.cache.daily_stats['date']}"
        )

    def display_menu(self) -> None:
        """
        Display the main menu with available scenarios for news retrieval.
        """
        
        print("\n--- Welcome to NewsA! ---")
        print("\nPlease choose an option:")

        options = [
            "Press 1 to show 3 random news articles.",
            "Press 2 to explore top news by category.",
            "Press 3 to search top news by keyword.",
            "Press 4 to search all news by keyword.",
            "Press 5 to display saved news.",
            "Press 6 to view translated top news."
        ]

        for option in options:
            print(option)
        print()

    def run_cli(self) -> None:
        """
        Main loop: display menu, prompt user input, and run selected scenario.
        """

        scenarios = {
            "1": ("Random news", self.run_random_news_scenario),
            "2": ("Top news by category", self.run_top_news),
            "3": ("Top news by keyword", self.run_keyword_top_news),
            "4": ("All news by keyword", self.run_everything_news),
            "5": ("Saved news", self.show_saved_news),
            "6": ("Translated top news", self.run_translated_top_news)
        }

        while True:
            self.display_menu()
            input_command = input("Enter a scenario number: ")

            if input_command == "0":
                break

            scenario = scenarios.get(input_command)
            if scenario:
                name, func = scenario
                logging.info(f"START scenario {input_command}: {name}")
                func()
                logging.info(f"END scenario {input_command}: {name}")
            else:
                print(
                "❌ Invalid choice. Please enter a valid scenario number."
            )
                    
    def run_random_news_scenario(self) -> None:
        """Run scenario for fetching and displaying random news articles."""
        all_news = self.service.fetch_random_news()
        logging.info("Completed fetch_random_news method.")
        for news in all_news:
            news = self.service.normalize_articles(news)
            self.display_news(news, display_stats=False)
        logging.info(
            f"Normalized and displayed {len(all_news)} articles."
        ) 

    def run_top_news(self) -> None:
        """Run scenario for fetching top news."""
        try:
            self.service.check_usage_limits()
        except error.LimitQueryError as e:
            logging.warning(e)
            print(e)
            return
        category = self.interface.ask_category()
        pagesize = self.interface.ask_pagesize()
        country = self.interface.ask_country()
        query_options = {
            "endpoint": "top_news",
            "category": category,
            "pagesize": pagesize,
            "country": country
        }
        self.service.create_query(**query_options)
        logging.info(
            f"Query created successfully with options: {query_options}"
        )
        self.navigate_news_pages()
    
    def run_keyword_top_news(self) -> None:
        """Run scenario for fetching top news by keyword."""
        try:
            self.service.check_usage_limits()
        except error.LimitQueryError as e:
            logging.warning(e)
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
            "pagesize": pagesize,
            "country": country
        }
        self.service.create_query(**query_options)
        logging.info(
            f"Query created successfully with options: {query_options}"
        )
        self.navigate_news_pages()
    
    def run_everything_news(self):
        """Run scenario to fetch all news articles by keyword"""
        try:
            self.service.check_usage_limits()
        except error.LimitQueryError as e:
            logging.info(e)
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
            "pagesize": pagesize,
            "sortby": sorted_by,
            "date_range_selection": from_to
        }
        if from_to == 4:
            query_options["from_date"] = self.interface.ask_date_from()
            query_options["to_date"] = self.interface.ask_date_to()

        self.service.create_query(**query_options)
        logging.info(
            f"Query created successfully with options: {query_options}"
        )
        self.navigate_news_pages()

    def show_saved_news(self) -> None:
        """
        Display saved news from the database 
        and provide options to delete or export them.
        """
        news = self.db.get_saved_news()
        if not news:
            print("No saved news found in the database.")
            logging.info("No saved news found.")
            return
        self.display_news(news, display_stats=False)

        logging.info(f"Retrieved {len(news)} saved news from database.")
        
        choice = self.interface.ask_delete_saved_news()
        if choice == 1:
            self.db.delete_saved_news()
            print("All saved news have been deleted from the database.")
            logging.info(f"Deleted {len(news)} saved news from database.")
        elif choice == 2:
            self.service.export_to_csv(news)
            print("Saved news exported to CSV file.")
            logging.info(f"Exported {len(news)} news, in CSV file")
        elif choice == 3:
            self.service.cache.export_to_json(news)
            print("Saved news exported to JSON file.")
            logging.info(f"Exported {len(news)} saved news to CSV file.")
        elif choice == 4:
            return
    
    def run_translated_top_news(self) -> None:
        """Run scenario for fetching top news with translation support."""

        try:
            self.service.check_usage_limits(translator=True)
        except (error.LimitQueryError, error.LimitTranslatorError) as e:
            logging.info(e)
            print(e)
            return
        translate = self.interface.ask_translate_mode()
        keyword = self.interface.ask_keyword()
        sorted_by = self.interface.ask_sorted_by()
        from_to = self.interface.ask_date_range()
        query_options = {
            "endpoint": "everything",
            "q": keyword,
            "translate": translate,
            "language": "en",
            "sortby": sorted_by,
            "date_range_selection": from_to
        }
        if from_to == 4:
            query_options["from_date"] = self.interface.ask_date_from()
            query_options["to_date"] = self.interface.ask_date_to()

        self.service.create_query(**query_options)
        logging.info(
            f"Successfully created query with options: {query_options}"
        )
        self.navigate_news_pages(language="uk")

if __name__ == "__main__":
    AppLogger.setup()
    sys.excepthook = AppLogger.log_uncaught_exceptions

    cli = CliApp()
    cli.run_cli()
        
        