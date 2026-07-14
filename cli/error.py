class CustomBaseError(Exception):
    """Base class for all custom exceptions."""
    pass

class ValidationError(CustomBaseError):
    """Base class for all input validation errors."""
    default_message = "Unknown validation error."

    def __init__(self, message=None):
        super().__init__(message or self.default_message)

class NotANumberError(ValidationError):
    default_message = "Please enter a valid number."

class EmptyKeywordError(ValidationError):
    default_message = "Please enter correct keyword."

class InvalidDateFormatError(ValidationError):
    default_message = "Please enter the 'From' date in the correct format."

class InvalidDateRangeError(ValidationError):
    """Raised when the 'From' date is outside the allowed range"""
    default_message = "The 'From' date must be yesterday or earlier."

class BlockedError(ValidationError):
    """News search is blocked for this option!"""
    def __init__(self, value, type_option):
        super().__init__(
            f"Validation failed: This {type_option} is blocked!"
            f"You entered: {value}"
        )
    
class WrongRangeError(ValidationError):
    def __init__(self, start, end):
        super().__init__(f"Please enter a number between {start} and {end}")
  

class NoDateFromError(CustomBaseError):
    """Raised when the required 'from' date is missing."""
    def __init__(self):
        super().__init__("No date 'from'. Unexpected state.")
    
class LimitQueryError(CustomBaseError):
    """Raised when the request limit is exceeded."""
    def __init__(self):
        super().__init__(
            "You have exceeded the request limit. "
            "Please try again later."
        )

class LimitTranslatorError(CustomBaseError):
    """Raised when the translation request limit is reached."""
    def __init__(self):
        super().__init__(
            "The limit for translation requests has been reached. "
            "Please try again later."
        )
class ResponseError(CustomBaseError):
    default_message = (
        "We couldn’t find any news for your query. "
        "Try refining your search terms."
    )

    def __init__(self, message=None):
        super().__init__(message or self.default_message)

class StatusResponseError(ResponseError):
    """Raised when NewsAPI returns a response with status='error'."""
    def __init__(self, status, code, api_message):
        self.status = status
        self.code = code
        self.api_message = api_message
        super().__init__(
            "We couldn’t find any news for your query. "
            "Try refining your search terms."
        )
class NetworkError(ResponseError):
    """
    Raised when a network-related issue occurs while
    attempting to fetch a response from NewsAPI.
    """
    def __init__(self, reason: str):
        self.details = reason
        super().__init__("Failed to fetch response from NewsAPI")

class TotalResultsError(ResponseError):
    """
    Raised when NewsAPI returns a valid response
    but no articles are found (totalResults = 0).
    """
    def __init__(self, totalresults):
        self.details = totalresults
        super().__init__(
            "We couldn’t find any news for your query.(totalResults = 0)"
        )

class InvalidResponseError(ResponseError):
    """
    Raised when NewsAPI returns nothing
    """
    def __init__(self, news):
        self.details = news
        super().__init__("We couldn’t find any news for your query.")