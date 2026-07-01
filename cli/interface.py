import logging
from .info_display import InfoDisplay
from backend.input_parser import InputParser
from cli import error


class Interface():


    def __init__(self, service):
        self.display = InfoDisplay()
        self.parser = InputParser()
        self.service = service
        

    def ask_with_parse(self, prompt_text: str, parser_name):
        """Template method for interactions"""
        
        while True:
            user_input = input(prompt_text).strip()
            try:
                valid_input = parser_name(user_input)
            except error.NotANumberError as e:
                self.show_error(e)
                continue
            except error.WrongRangeError as e:
                logging.warning(
                    f"Validation failed: entered number {e.value} "
                    f"(start={e.start}, end={e.end})"
                    )
                self.show_error(e)
                continue
            except error.EmptyKeywordError as e:
                logging.warning(
                    f"Validation failed: empty keyword entered!"
                    )
                self.show_error(e)
                continue
            except error.BlockedError as e:
                logging.warning(
                    f"Validation failed: this {e.type_option} is blocked!"
                    f"Entered: {e.value}"
                    )
                self.show_error(e)
                continue
            except error.InvalidDateFormatError as e:
                logging.warning(
                    f"Validation failed: entered incorrect date format!"
                    f"Entered: {e.value}"
                    )
                self.show_error(e)
                continue
            except error.InvalidDateRangeError as e:
                logging.warning(
                    f"Validation failed: entered incorrect date range!"
                    f"Entered: {e.value}"
                    )
                self.show_error(e)
                continue
            except error.ScenarioError as e:
                logging.error(
                    "Raised when the scenario reaches an invalid"
                    "or unexpected state (critical error)."
                    f"Error message: {e.value}"
                    )
                break
            
            return valid_input

    def ask_category(self) -> str:
        """Ask the category number from the user"""
        self.display.categories()
        category = self.ask_with_parse(
            "Enter a chosen category number: ",
            self.parser.category
            )
        print(f"You selected: {category.capitalize()}\n")
        return category
    
    def ask_keyword(self) -> str:
        """Prompt the user to enter search keywords."""
        self.display.keyword()
        keyword = self.ask_with_parse(
            "Enter what you search:",
            self.parser.clean_query
            )
        print(f"You entered: {keyword}\n")
        return keyword

    def ask_pagesize(self) -> int:
        """Ask the page size from the user"""
        self.display.pagesize()
        pagesize = self.ask_with_parse(
            "Enter a number between 1 and 100: ",
            self.parser.pagesize
            )
        print(f"You entered: {pagesize}\n")
        return pagesize

    def ask_sorted_by(self) -> str:
        """Ask the user to choose a sorting option"""
        self.display.sorted_by()
        sorted_by = self.ask_with_parse(
            "Enter an option number: ",
            self.parser.sorted_by
            )      
        print(f"You selected: {sorted_by[1].split('  -  ')[0]}\n")
        return sorted_by[0]
          
    def ask_country(self) -> str:
        """Ask the country number from the user"""
        self.display.countries()
        country = self.ask_with_parse(
            "Enter a chosen country number: ",
            self.parser.country
            )
        print(f"You selected: {country[1]}\n")
        return country[0]

    def ask_language(self) -> str:
        """Prompt the user to select a language."""
        self.display.languages()
        language = self.ask_with_parse(
            "Enter a chosen language number: ",
            self.parser.language
            )
        print(f"You selected: {language[1]}\n")
        return language[0]

    def ask_date_range(self) -> str:
        """Prompt the user to select a time period option."""
        self.display.date_range()
        date_range = self.ask_with_parse(
            "Enter an option number: ",
            self.parser.date_range
            )
        print(f"You selected: {date_range[1]}")
        return date_range[0]
    
    def ask_date_from(self) -> str:
        """Prompt the user to enter a valid 'from' date for the news search"""
        self.display.date_from()
        date_from = self.ask_with_parse(
            "Enter 'from' date: ",
            self.parser.date_from
            )
        return date_from
    
    def ask_date_to(self) -> str:
        """Prompt the user to enter a valid 'to' date for the news search"""
        self.display.date_to()
        date_to = self.ask_with_parse(
            "Enter 'to' date: ",
            self.parser.date_to
            )
        return date_to
    
    def get_navigation_input(self):
        """Ask the user whether to go forward, backward, or exit news browsing"""
        print("\n===== Choose direction =====")
        prev_page, next_page = self.service.has_next_or_previous_page()
        if prev_page:
            print(f"Enter 'prev' ← --- Previous page")
        if next_page:
            print(f"Enter 'next' → --- Next page")
        
        print("For save all news and exit enter --- 'save'")
        print("For exit Enter --- 'exit' ✖")
        
        while True:
            user_input = input("Enter a chosen option: ").strip()
            if user_input == "prev" and prev_page:
                direction = "prev"
            elif user_input == "next" and next_page:
                direction = "next"
            elif user_input == "exit" or user_input == "save":
                direction = user_input
            else:
                print("⚠️ Invalid option")
                continue
            return direction
    
    def ask_delet_saved_news(self):
        """Asks the user whether to delete all news?"""
        self.display.confirm_delete_news()
        choice = self.ask_with_parse(
            "Enter your answer: ",
            self.parser.delete_news
            )
        return choice
    
    def ask_translate_mode(self):
        """Ask user what translete"""
        self.display.translate()
        choice = self.ask_with_parse(
            "Enter your choice: ",
            self.parser.translate
            )
        return choice
    
    def show_error(self, e):
        print(f"\n[!] {e}\n")