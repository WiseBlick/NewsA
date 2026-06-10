from datetime import date
from backend.service import NewsServices
import config


class CliApp:


    def __init__(self):
        self.service = NewsServices()

    def select_endpoint(self):
        """Ask user to select search mode (top headlines or everything)."""
        print("\n=== Choose type news ===")
        print("1 - Top-news")
        print("2 - All news")
        while True:
            user_input = input("Enter a chosen type number: ").strip()
            if user_input == "1":
                return "top_news"
            elif user_input == "2":
                return "everything"
            else:
                print("Error: please enter a number from the list!\n")
                continue


    def input_category(self):
        """Get the category number from the user"""
        self.display_all_categories()
        while True:
            user_input = input("Enter a chosen category number: ").strip()
            try:
                category_choice = int(user_input)
            except ValueError:
                print("Error: please enter a valid number!\n")
                continue
            category = self.service.validate_category(category_choice)
            if not category:
                print("Error: please enter a number from the list!\n")
                continue
            print(f"You selected: {category.capitalize()}\n")
            return category
        
    def input_pagesize(self):
        """Get the page size from the user"""
        print("\n=== How many articles would you like? ===")
        print("Allowed range is 1 to 100\n")
        while True:
            user_input = input("Enter a number between 1 and 100: ").strip()
            try:
                pagesize_choice = int(user_input)
            except ValueError:
                print("Error: please enter a valid number!\n")
                continue
    
            pagesize = self.service.validate_pagesize(pagesize_choice)
            if not pagesize:
                print("Error: please enter a number between 1 and 100.\n")
                continue
            print(f"You entered: {pagesize}\n")
            return pagesize
    
    def input_country(self):
        """Get the country number from the user"""
        self.display_all_countries()
        while True:
            user_input = input("Enter a chosen country number: ").strip()
            try:
                country_choice = int(user_input)
            except ValueError:
                print("Error: please enter a valid number!\n")
                continue
            if country_choice == 0:
                return None
            country, blocked = self.service.validate_country(country_choice)
            if not country:
                print("Error: please enter a number from the list!\n")
                continue
            if blocked:
                print("Error: news search is blocked for this country.\n")
                continue
            
            print(f"You selected: {country[1].capitalize()}\n")
            return country[0]

    def ask_search_terms(self):
        """Prompt the user to enter search keywords."""
        print("\n===== Enter keyword for serching =====")
        while True:
            user_input = input("Enter what you search:").strip()
            keywords = self.service.clean_query(user_input)
            if not keywords:
                print("Enter correct keyword!\n")
                continue
            print(f"You entered: {keywords}\n")
            return keywords
        
    def ask_language(self):
        """Prompt the user to select a language."""
        self.display_languages()
        while True:
            user_input = input("Enter a chosen language number: ").strip()
            try:
                language_choice = int(user_input)
            except ValueError:
                print("Error: please enter a valid number!\n")
                continue
            if language_choice == 0:
                return None
            language, blocked = self.service.validate_language(language_choice)
            if not language:
                print("Error: please enter a number from the list!\n")
                continue
            if blocked:
                print("Error: news search is blocked for this language.\n")
                continue
            print(f"You selected: {language[1].capitalize()}\n")
            return language[0]

    def get_navigation_input(self):
        """Ask the user whether to go forward, backward, or exit news browsing"""
        print("\n===== Choose direction =====")
        prev_page, next_page = self.service.has_next_or_previous_page()
        if prev_page:
            print(f"Enter prev ← --- Previous page")
        if next_page:
            print(f"Enter next → --- Next page")
        print(f"Enter exit ✖ --- Exit")
        
        while True:
            user_input = input("Enter a chosen option: ").strip()
            if user_input == "prev" and prev_page:
                direction = "prev"
            elif user_input == "next" and next_page:
                direction = "next"
            elif user_input == "exit":
                direction = "exit"
            else:
                print("⚠️ Invalid option")
                continue
            return direction

    def sorted_by_choice(self):
        """Ask the user to choose a sorting option"""
        self.display_sorted_by()
        while True:
            user_input = input("Enter an option number: ").strip()
            try:
                choice = int(user_input)
            except ValueError:
                print("Error: please enter a valid number!\n")
                continue
            if choice == 0:
                return None
            sort_option = self.service.validate_sorted_by(choice)
            if not sort_option:
                print("Error: please enter a number from the list!\n")
                continue
            
            print(f"You selected: {sort_option[1].split('  -  ')[0]}\n")
            return sort_option[0]

    def input_from_to(self):
        """
        Prompt the user to select a time period option (0–4).
        Validates input and returns the chosen option, or None if '0' (all dates) is selected.
        """
        self.display_from_to_option()
        while True:
            user_input = input("Enter an option number: ").strip()
            try:
                choice = int(user_input)
            except ValueError:
                print("Error: please enter a valid number!\n")
                continue
            if choice == 0:
                return None
            from_to_option = self.service.validate_from_to_option(choice)
            if not from_to_option:
                print("Error: please enter a number from the list!\n")
                continue
            
            return from_to_option
        
    def prompt_date_from(self):
        """Prompt the user to enter a valid 'from' date for the news search"""
        self.display_from()
        
        while True:
            user_input = input("Enter date: ").strip()
            date_from = self.service.validate_from(user_input)
            if not date_from:
                print("Error: please enter data in correct standart!\n")
                continue
                
            return date_from
        
    def prompt_date_to(self):
        """Prompt the user to enter a valid 'to' date for the news search"""
        self.display_to()
        while True:
            user_input = input("Enter date: ").strip()
            date_to = self.service.validate_to(user_input)
            if not date_to:
                print("Error: please enter data in correct standart and period!\n")
                continue

            return date_to  
        
    # Display methods
        
    def display_from_to_option(self):
        """Display menu for selecting a time period"""
        print("\nChoose the time period you need:")
        print("0 - Search all dates")
        print("1 - Last day")
        print("2 - Last week")
        print("3 - last 30 days")
        print("4 - Enter manually")
       
    

    def display_from(self):
        """Display instructions for entering the 'from' date"""
        print("\nEnter the start date (From) for the news search:")
        print(f"Use the format: {date.today()}")

    def display_to(self):
        """Display instructions for entering the 'to' date"""
        print("\nEnter the end date (To) for the news search:")
        print(f"Use the format: {date.today()}")

    def display_all_categories(self):
        """Display list of categories"""
        i = 1
        print("\n=== Choose from possible categories ===")
        for category in config.ALL_CATEGORIES:
            print(f"{i}---{category.capitalize()}")
            i += 1
        print("\n")
    
    def display_all_countries(self):
        """Display list of countries"""
        print("\n=== Choose from possible countries ===")
        countries = list(config.COUNTRIES.values())
        print("0 - All country")
        for i, country in enumerate(countries, start=1):
            # Left-align string and pad to 25 characters
            blocked = self.service.check_blocked(country)
            if blocked:
                country += " [BLOCKED]"
            formatted = f"{i} - {country.capitalize()}".ljust(30)
            print(formatted, end="")
            if i % 3 == 0:   # Insert a newline after every 3 countries
                print()
        print("\n")
    
    def display_languages(self):
        """Display list of languages"""
        print("\n=== Choose from possible languages ===")
        languages = list(config.LANGUAGES.values())
        print("0 - All languages")
        for i, language in enumerate(languages, start=1):
            blocked = self.service.check_blocked(language)
            if blocked:
                language += " [BLOCKED]"
            formatted = f"{i} - {language.capitalize()}".ljust(25)
            print(formatted, end="")
            if i % 3 == 0:
                print()
        print("")

    def display_sorted_by(self):
        """Display available sorting options"""
        print("\n=== Choose a sorting option ===")
        print("0 - Without sorting")
        for i, option in enumerate(config.SORTED_BY.values(), start=1):
            print(f"{i}. {option}")
        print()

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
                t = 1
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
        print(f"Current page: {self.service.current_page}_______Total pages: {self.service.total_page}")
        print("-" * 100)
        print(f"Технічні дані - обіцянок сторінок:{self.service.compensated_total_pages}")
        print(f"Всього новин у кеші - {self.service.total_news_count}")
        # DEBUG: tracks number of NewsAPI requests used for pagination logic
        print(self.service.cache.current_query_count)

    def run_top_news(self) -> None:
        """Run scenario for fetching top news."""
        category = self.input_category()
        pagesize = self.input_pagesize()
        country = self.input_country()
        query_options = {
            "endpoint": "top_news",
            "category": category,
            "pagesize": pagesize,
            "country": country
        }
        self.service.create_query(**query_options)
        self.news_navigation()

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

            

            page_direction = self.get_navigation_input()
            if page_direction == "exit":
                break
            else:
                continue
    
    def run_keyword_top_news(self):
        """Run scenario for fetching top news by keyword."""
        keyword = self.ask_search_terms()
        category = self.input_category()
        pagesize = self.input_pagesize()
        country = self.input_country()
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
        keyword = self.ask_search_terms()
        language = self.ask_language()
        pagesize = self.input_pagesize()
        sorted_by = self.sorted_by_choice()
        from_to = self.input_from_to()
        query_options = {
            "endpoint": "everything",
            "q": keyword,
            "language": language,
            "pagesize": pagesize,
            "sortby": sorted_by,
            "date_range_selection": from_to
        }
        if from_to == 4:
            query_options["from_date"] = self.prompt_date_from()
            query_options["to_date"] = self.prompt_date_to()

        self.service.create_query(**query_options)
        
        self.news_navigation()


if __name__ == "__main__":
    cli = CliApp()
    cli.run()
        
        