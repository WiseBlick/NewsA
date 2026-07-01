import config
from datetime import date

class InfoDisplay():

    def categories(self):
        """Display list of categories"""
        
        print("\n=== Choose from possible categories ===")
        for i, category in enumerate(config.CATEGORIES, start=1):
            print(f"{i}---{category.capitalize()}")
        print()

    def keyword(self):
        """Display information"""
        print("\n===== Enter keyword for serching =====")
        print("Keywords Rules\n"
            "When entering keywords, please follow these rules:\n"
            "✅ Allowed: letters, numbers, and spaces.\n"
            "✅ Allowed: short, meaningful words or phrases (e.g., sports, Ukraine news, AI 2026).\n"
            "❌ Not allowed: special characters or symbols (e.g., !@#$%^&*, ???).\n"
            "❌ Not allowed: empty input or meaningless strings.\n"
            )
        
    def pagesize(self):
        """Display information"""
        print("\n=== How many news would you like? ===")
        print("Allowed range is 1 to 100\n")

    def sorted_by(self):
        """Display available sorting options"""
        print("\n=== Choose a sorting option ===")
        for i, (key, option) in enumerate(config.SORTED_BY_LIST):
            print(f"{i}. {option}")
        print()

    def countries(self):
        """Display list of countries"""
        print("\n=== Choose from possible countries ===")
        for i, (key, country) in enumerate(config.COUNTRIES_LIST):
            formatted = f"{i} - {country.capitalize()}".ljust(30)
            print(formatted, end="")
            if i % 3 == 0:
                print()
        print()

    def languages(self):
        """Display list of languages"""
        print("\n=== Choose from possible languages ===")
        for i, (key, language) in enumerate(config.LANGUAGES_LIST):
            formatted = f"{i} - {language.capitalize()}".ljust(25)
            print(formatted, end="")
            if i % 3 == 0:
                print()
        print()

    def date_range(self):
        """Display menu for selecting a time period"""
        print("\nChoose the time period you need:")
        
        for i, (key, data_range) in enumerate(config.DATA_RANGE_LIST):
            print(f"{i} - {data_range}")

    def date_from(self):
        """Display instructions for entering the 'from' date"""
        print("\nEnter the start date (From) for the news search:")
        print(f"Use the format: {date.today()}")
        print(f"The date must be yesterday or any earlier date (not today).")

    def date_to(self):
        """Display instructions for entering the 'to' date"""
        print("\nEnter the end date (To) for the news search:")
        print(f"Use the format: {date.today()}")
        print("The 'To' date must be today or any earlier date, "
            "but not earlier than the 'From' date.\n")

    def confirm_delete_news(self) -> None:
        """Ask user whether to delete all saved news"""
        print("[1] Delete all saved news")
        print("[2] Export all saved news in file CSV")
        print("[3] Export all saved news in file JSON")
        print("[4] Keep saved news and exit")

    def translate(self):
        """Prompt user to choose translation mode"""
        print("\nChoose translation option:")
        print("[1] Translate only titles (5 news per page)")
        print("[2] Translate titles and descriptions (3 news per page)")

    def limit_massages(self, query):
        massages = {
            1: "News request limit reached.",
            2: "The limit for translation requests has been reached."
        }
        return massages[query]
    
    def get_localized_labels(self, language: str) -> dict:
        """Return article labels in Ukrainian or English."""
        if language == "ua":
            labels_dict = {
                "author": "Автор",
                "published_at": "Опубліковано",
                "description": "Опис",
                "count_char": "символів у цій статті",
                "url": "Посилання на новину",
                "image_url": "Посилання на картинку"
            }
        else:
            labels_dict = {
                "author": "Author",
                "published_at": "Published",
                "description": "Description",
                "count_char": "chars in this articles",
                "url": "Link to news",
                "image_url": "Link to the picture"
            }
        return labels_dict
            
       