from datetime import datetime, timezone

import config


class InfoDisplay:

    def categories(self) -> None:
        """Display numbered list of available categories from config."""
        print("\n=== Choose from possible categories ===")
        for i, category in enumerate(config.CATEGORIES, start=1):
            print(f"[{i}] --- {category.title()}")
        print()

    def keyword(self) -> None:
        """Display keyword input rules for searching news."""
        print("\n===== Enter keyword for searching =====")
        print(
            "Keywords Rules\n"
            "When entering keywords, please follow these rules:\n"
            "✅ Allowed: letters, numbers, and spaces.\n"
            "✅ Allowed: short, meaningful words or phrases "
                "(e.g., sports, Ukraine news, AI 2026).\n"
            "❌ Not allowed: special characters or symbols "
                "(e.g., !@#$%^&*, ???).\n"
            "❌ Not allowed: empty input or meaningless strings.\n"
        )
        
    def pagesize(self) -> None:
        """Display page size selection rules."""
        print("\n=== How many news would you like? ===")
        print("Allowed range is 1 to 100\n")

    def sorted_by(self) -> None:
        """Display available sorting options for news."""
        print("\n=== Choose a sorting option ===")
        print("Note:")
        print(" • Relevancy may not return all news")
        print(" • Popularity may not find any news")
        for i, option in enumerate(config.SORTED_BY):
            print(f"[{i}] --- {option.name}")
        print()

    def countries(self) -> None:
        """Display numbered list of available countries in columns."""
        print("\n=== Choose from possible countries ===")
        for i, country in enumerate(config.COUNTRIES):
            formatted = (
                f"[{i}] - {country.name.capitalize()} "
                f"{'[BLOCKED]' if country.blocked else ''}".ljust(30)
            )
            print(formatted, end="")
            if i % 3 == 0:
                print()
        print()

    def languages(self) -> None:
        """Display numbered list of available languages in columns."""
        print("\n=== Choose from possible languages ===")
        for i, language in enumerate(config.LANGUAGES):
            formatted = (
                f"[{i}] - {language.name.capitalize()} "
                f"{'[BLOCKED]' if language.blocked else ''}".ljust(30)
            )
            print(formatted, end="")
            if i % 3 == 0:
                print()
        print()

    def date_range(self) -> None:
        """Display menu for selecting a time period"""
        print("\nChoose the time period you need:")
        for i, data_ranges in enumerate(config.DATA_RANGES):
            print(f"[{i}] - {data_ranges.name}")
        print()

    def date_from(self) -> None:
        """Display instructions for entering the start ('From') date."""
        date_exemple = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        print("\nEnter the start date (From) for the news search:")
        print(f"Use the format: {date_exemple} (YYYY-MM-DD)")
        print("The date must be yesterday or any earlier date.")
        print("News is available for the last 30 days.")

    def date_to(self) -> None:
        """Display instructions for entering the end ('To') date."""
        date_exemple = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        print("\nEnter the end date (To) for the news search:")
        print(f"Use the format: {date_exemple} (YYYY-MM-DD)")
        print(
            "The 'To' date must be today or any earlier date, "
            "but not earlier than the 'From' date.\n"
        )
        print(f"[{config.EDIT_FROM}] Edit 'from' date\n")

    def all_actions(self) -> None:
        """Display menu for deleting or exporting saved news."""
        print("\n=== Manage saved news ===")
        print("[1] Delete all saved news")
        print("[2] Export all saved news in file CSV")
        print("[3] Export all saved news in file JSON")
        print("[4] Keep saved news and exit")

    def translate(self) -> None:
        """Display available translation options for news output."""
        print("\n=== Choose translation option ===")
        print("[1] Translate only titles (5 news per page)")
        print("[2] Translate titles and descriptions (3 news per page)")
    
    def get_localized_labels(self, language: str) -> dict[str, str]:
        """
        Return localized article labels based on 
        the given language code ('uk' or 'en').
        """
        labels = {
            "uk": {
                "author": "Автор",
                "published_at": "Опубліковано",
                "description": "Опис",
                "count_char": "символів у цій статті",
                "url": "Посилання на новину",
                "image_url": "Посилання на картинку"
            },
            "en": {
                "author": "Author",
                "published_at": "Published",
                "description": "Description",
                "count_char": "chars in this article",
                "url": "Link to news",
                "image_url": "Link to the picture"
            }
        }
        return labels.get(language, labels["en"])
            
    def news_action(self, choice, news_len) -> tuple[str, tuple[str, int]]:

        message_dict = {
            1: "All saved news have been deleted from the database.",
            2: "Saved news exported to CSV file.",
            3: "Saved news exported to JSON file."
        }
        logging_dict = {
            1: ("Deleted %s saved news from database.", news_len),
            2: ("Exported %s news, in CSV file", news_len),
            3: ("Exported %s saved news to CSV file.", news_len)
        }
        return message_dict[choice], logging_dict[choice]
    
    def about_project(self) -> None:
        """Display information about project"""
        print(
            "\nNewsA CLI\n"
            "Version: 0.5.0\n"

            "Author: Volodymyr Mohnyuk\n"

            "A command-line application for browsing and managing\n"
            "news using NewsAPI.\n"

            "Features:\n"
            " • Search news\n"
            " • Save articles\n"
            " • Export to CSV and JSON\n"
            " • Integration with NewsAPI\n"
            " • News buffering system\n"
            " • Pagination support\n"
            " • Keyword search\n"
            " • Filtering by parameters\n"
            " • Handling NewsAPI limitations (fewer results than requested)\n"
            " • Multiple news scenarios\n"
            " • SQLite integration\n"
            " • Translation of news to Ukrainian\n"
        )
    
    def navigation(self, prev_page: bool, next_page: bool) -> None:
        print()
        print("===== Choose option =====")
        if prev_page:
            print(f"[{config.CMD_PREV}] Previous page")
        if next_page:
            print(f"[{config.CMD_NEXT}] Next page")
        print()
        print(f"[{config.CMD_SAVE}] Save articles")
        print(f"[{config.CMD_BACK}] Back to main menu")
        print()