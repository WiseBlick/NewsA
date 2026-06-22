import logging
from pathlib import Path
from datetime import date

from backend.service import NewsServices
from cli.interface import Interface
from cli.info_display import InfoDisplay


class CliApp:


    def __init__(self):
        self.service = NewsServices()
        self.display = InfoDisplay()
        self.interface = Interface()
    
    def news_navigation(self):
        """Handle page navigation for news results."""
        page_direction = None
        while True:
            news = self.service.get_news(page_direction)
            # TODO: log errors
            if news.get("status") == "error":
                print("❌ No respounce from server! ❌")
                break
            if news.get("totalResults", 0) == 0: 
                print("❌ No news found! ❌")
                break
            if not news:
                print("❌ Помилка в коді! Такого бути не має ніколи ❌")
                break
            self.display_news(news)

            page_direction = self.interface.get_navigation_input()
            if page_direction == "exit":
                break
            else:
                continue

    # Display methods

    def display_news(self, news, display_stats=True):
        """
        Display a list of news articles with formatted details.

        Shows source, author, publication date, title, description, 
        character count (if available), URL, and image. 
        Optionally displays overall statistics after listing articles.
        Returns True if articles were displayed, False if no articles found.
        """
        if not news.get("articles"):
            print("Error")
            return False
        
        for values in news["articles"]:
            published = self.service.format_date(values["publishedAt"])
            author = values["author"] or "Unknown"
            description = values["description"] or "Missing"
            image = values["urlToImage"] or "No image"
            category = news.get("category", None)
            if values.get('count_char'):
                count_char = f"+{values['count_char']} chars in this articles"
            else:
                count_char = ""
            print("")
            if category:
                print(f"==== {category.capitalize()} ====")
            print(f"{values['source']['name']} | Author: {author} | Published: {published}")
            print(f"--- {values['title']} ---")
            print(f"Description: {description}")
            print(count_char)
            print(values["url"])
            print(image)
            print("-" * 100)

        print(f"Find: {news["totalResults"]} news, display {len(news["articles"])} news")
        if display_stats:
            self.display_stats()
        return True

    def display_stats(self) -> None:
        """Display statistics about the current page"""

        print("-" * 100)
        print(f"Current page: {self.service.current_page}---------Total pages: {self.service.total_page}")
        print("-" * 100)
        print(f"Технічні дані - обіцянок сторінок:{self.service.compensated_total_pages}")
        print(f"Всього новин у кеші - {self.service.total_news_count}")
        # DEBUG: tracks number of NewsAPI requests used for pagination logic
        print(self.service.cache.current_query_count)

    def display_menu(self):
        """Display the main menu for selecting a scenario."""
        print("\n--- Welcome in NewsA! ---")
        print("\nPlease choose an option:")
        print("Type 1 to run a test scenario!")
        print("Type 2 to show random 3 news!")
        print("Press 3 to view top-news from a chosen category.")
        print("Press 4 to search for top news by keyword.")
        print("Press 5 to search for all news by keyword.\n")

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
                self.interface.ask_language()
                logging.info("=====END testing scenario=====")
            elif input_command == "2":
                all_news = self.service.rand_news()
                for news in all_news:
                    self.display_news(news, display_stats=False)
                print(self.service.cache.current_query_count)

            elif input_command == "3":
                self.run_top_news()
                
            elif input_command == "4":
                self.run_keyword_top_news()

            elif input_command == "5":
                self.run_everything_news()

            else:
                print("❌ Введи щось з можливих варіантів!")
        return True
                
    
    def run_top_news(self) -> None:
        """Run scenario for fetching top news."""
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
        self.news_navigation()
    
    def run_keyword_top_news(self):
        """Run scenario for fetching top news by keyword."""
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
        self.news_navigation()
    
    def run_everything_news(self):
        """Run scenario to fetch all news articles by keyword"""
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
        
        self.news_navigation()


if __name__ == "__main__":
    cli = CliApp()

    Path("logs").mkdir(exist_ok=True)

    logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler("logs/app.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
    cli.run()
        
        