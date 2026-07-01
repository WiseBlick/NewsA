class CustomBaseError(Exception):

    def __init__(self, value):
        self.docstring = self.__doc__
        self.value = value
        self.message = f"Error: {self.docstring} (Your input: {value})"
        super().__init__(self.message)
    
class NotANumberError(CustomBaseError):
    """Please enter a valid number!"""
    pass

class EmptyKeywordError(CustomBaseError):
    """Please enter correct keyword!"""
    pass

class InvalidDateFormatError(CustomBaseError):
    """Please enter the 'From' date in the correct format."""
    pass

class InvalidDateRangeError(CustomBaseError):
    """
    Raised when the 'From' date is outside the allowed range 
    (must be yesterday or earlier).
    """
    pass

class BlockedError(CustomBaseError):
    """News search is blocked for this option!"""
    def __init__(self, value, type_option):
        self.type_option = type_option
        self.value = value
        self.message = (
            f"Validation failed: This {type_option} is blocked!"
            f"You entered: {value}"
            )
        super(CustomBaseError, self).__init__(self.message)
    

class WrongRangeError(CustomBaseError):
    """please enter a number between 1 and 100"""
    def __init__(self, value, start, end):
        self.value = value
        self.start = start
        self.end = end
        self.message = (f"Please enter a number between {start} and {end}")
        super(CustomBaseError, self).__init__(self.message)
  
class ScenarioError(CustomBaseError):
    """
    Raised when the scenario reaches an invalid
    or unexpected state (critical error).
    """
    pass

class StatusResponseError(CustomBaseError):
    """Status response is error"""
    def __init__(self, news):
        self.value = news
        self.message = (
            f"Response error:\n"
            f"status: {news['status']}\n"
            f"code: {news['code']}\n"
            f"message: {news['message']}\n"
        )
        super(CustomBaseError, self).__init__(self.message)
    
class LimitQueryError(CustomBaseError):
    """Raised when the request limit is exceeded."""
    def __init__(self):
        self.message = (
            "You have exceeded the request limit. "
            "Please try again later."
        )
        super(CustomBaseError, self).__init__(self.message)

class LimitTranslatorError(CustomBaseError):
    """Raised when the translation request limit is reached."""
    def __init__(self):
        self.message = (
            "The limit for translation requests has been reached. "
            "Please try again later."
        )
        super(CustomBaseError, self).__init__(self.message)