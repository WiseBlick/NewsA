import sys
import logging
from pathlib import Path

from backend.service import NewsServices
from cli import error
from cli.interface import Interface
from db.database import NewsStorage
from translation.translator_service import FreeTranslator


class CliApp:


    def __init__(self):
        self.translator = FreeTranslator()
        self.service = NewsServices(self.translator)
        self.db = NewsStorage(self.service)
        self.interface = Interface(self.service)
        
    def news_navigation(self, language="en"):
        """Handle page navigation for news results."""
        page_direction = None
        while True:
            try:
                news = self.service.get_news(page_direction)
            except error.StatusResponseError as e:
                logging.warning(f"{e}")
            if not news:
                print("We couldn’t find any news for your query. "
                      "Try refining your search terms.")
                break
            news = self.service.news_normalization(news)
            self.display_news(news, language=language)
            
            page_direction = self.interface.get_navigation_input()
            if page_direction == "exit":
                break
            if page_direction == "save":
                added_news, skipped_news = self.db.save_news()
                print(f"Successfully saved news: {added_news}")
    
                if skipped_news > 0:
                    print(f"Skiped news: {skipped_news}")
                logging.info(
                    f"Saved news: {added_news}, Skiped news: {skipped_news}"
                )
                break
            else:
                continue

    def display_news(self, news, display_stats=True, language="en"):
        """Display a list of news articles with formatted details."""
        lang = self.interface.display.get_localized_labels(language)
        for value in news:
            if value.get("category"):
                print(f"==== {value.get("category").capitalize()} ====")
            print(f"{value['source_name']} | {lang['author']}: {value['author']}"
                f"| {lang['published_at']}: {value['published_at']}"
            )
            print(f"\n--- {value['title']} ---\n")
            print(f"{lang['description']}: {value['description']}")
            print(f"+{value['count_char']} {lang['count_char']}")
            print(f"{lang['url']}:")
            print(value["url"])
            print(f"{lang['image_url']}:")
            print(value['image_url'])
            print("-" * 100)

        print(f"Find: {self.service.total_results} news, display {len(news)} news")
        if display_stats:
            self.display_stats()
        return True

    def display_stats(self) -> None:
        """Display statistics about the current page"""

        print("-" * 50)
        print(
            f"Current page: {self.service.current_page} "
            f"--------- Total pages: {self.service.total_page}"
        )
        print("-" * 50)
        print(
            f"Technical data - promised pages: "
            f"{self.service.compensated_total_pages}"
        )
        print(
            f"Total news in cache: "
            f"{self.service.total_news_in_cache}"
        )

        logging.info(
            "Stats of query! Total query: "
            f"{self.service.cache.daily_stats['query_count']}, "
            f"MyMemory chars used: {self.service.cache.daily_stats['chars_count']}, "
            f"Day: {self.service.cache.daily_stats['date']}"
        )

        print(self.service.cache.daily_stats)

    def display_menu(self):
        """Display the main menu for selecting a scenario."""
        print("\n--- Welcome in NewsA! ---")
        print("\nPlease choose an option:")
        print("Type 1 to run a test scenario!")
        print("Type 2 to show random 3 news!")
        print("Press 3 to view top-news from a chosen category.")
        print("Press 4 to search for top news by keyword.")
        print("Press 5 to search for all news by keyword.")
        print("Press 6 to show all saved news.")
        print("Press 7 to view translated top-news.\n")

    def run(self):
        """Prompt the user to choose which scenario to run."""
        while True:
            self.display_menu()
            input_command = input("Enter the scenario number: ")

            if input_command == "0":
                break
            elif input_command == "1":
                # for some testing things
                logging.info("=====START testing scenario=====")
                
                logging.info("=====END testing scenario=====")
            elif input_command == "2":
                logging.info("=====START scenario №2 random 3 news=====")
                self.run_random_news()
                logging.info("=====END scenario №2 random 3 news=====")

            elif input_command == "3":
                logging.info("=====START scenario №3 top-news=====")
                self.run_top_news()
                logging.info("=====END scenario №3 top-news=====")
                
            elif input_command == "4":
                logging.info("====START scenario №4 top-news by keywords====")
                self.run_keyword_top_news()
                logging.info("====END scenario №4 top-news by keywords====")

            elif input_command == "5":
                logging.info("=====START scenario №5 any news=====")
                self.run_everything_news()
                logging.info("=====END scenario №5 any news=====")

            elif input_command == "6":
                logging.info("=====START scenario №6 saved news=====")
                self.show_saved_news()
                logging.info("=====END scenario №6 saved news=====")
            
            elif input_command == "7":
                logging.info("=====START scenario №7 translated top-news=====")
                self.translated_top_news()
                logging.info("=====END scenario №7 translated top-news=====")

            else:
                print("❌ Enter one of this scenario!")
        return True
                
    def run_random_news(self):
        """Run scenatio for fetching random news"""
        all_news = self.service.rand_news()
        logging.info("Finished rand_news method!")
        for news in all_news:
            news = self.service.news_normalization(news)
            self.display_news(news, display_stats=False)
        logging.info(
            f"Finished normalization and display of {len(all_news)} news"
        ) 
        print(self.service.cache.daily_stats)

    def run_top_news(self) -> None:
        """Run scenario for fetching top news."""
        try:
            self.service.check_limit()
        except (error.LimitQueryError) as e:
            logging.info(e)
            return print(e)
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
        logging.info("Success create query!")
        self.news_navigation()
    
    def run_keyword_top_news(self):
        """Run scenario for fetching top news by keyword."""
        try:
            self.service.check_limit()
        except (error.LimitQueryError) as e:
            logging.info(e)
            return print(e)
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
        logging.info("Succes create query!")
        self.news_navigation()
    
    def run_everything_news(self):
        """Run scenario to fetch all news articles by keyword"""
        try:
            self.service.check_limit()
        except (error.LimitQueryError) as e:
            logging.info(e)
            return print(e)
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
        logging.info("Succes create query!")
        self.news_navigation()

    def show_saved_news(self):
        """Show all saved news in database"""
        news = self.db.get_saved_news()
        self.display_news(news, display_stats=False)
        logging.info(f"Get {len(news)} news from database")
        choice = self.interface.ask_delet_saved_news()
        if choice == 1:
            self.db.delete_saved_news()
            print("All saved news from the database has been deleted.!")
            logging.info(f"Deleted {len(news)} news from database")
        elif choice == 2:
            self.service.export_to_csv(news)
            print("Saved files exported to a csv file!")
            logging.info(f"Exported {len(news)} news, in CSV file")
        elif choice == 3:
            self.service.cache.export_to_json(news)
            print("Saved files exported to a json file!")
            logging.info(f"Exported {len(news)} news, in JSON file")
        elif choice == 4:
            return True
    
    def translated_top_news(self) -> None:
        """Run scenario for fetching top news."""
        try:
            self.service.check_limit(translator=True)
        except (error.LimitQueryError, error.LimitTranslatorError) as e:
            logging.info(e)
            return print(e)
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
        logging.info("Succes create query!")
        self.news_navigation(language="ua")

        
def log_uncaught_exceptions(exc_type, exc_value, exc_traceback):
    logging.critical(
        "Uncaught exception", exc_info=(exc_type, exc_value, exc_traceback)
    )
if __name__ == "__main__":
    cli = CliApp()

    Path("logs").mkdir(exist_ok=True)

    logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler("logs/app.log", encoding="utf-8"),
        # logging.StreamHandler()
        ]
    )
    sys.excepthook = log_uncaught_exceptions
    cli.run()
        
        