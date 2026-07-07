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
    default_message = ("The 'From' date must be yesterday or earlier.")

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

class StatusResponseError(CustomBaseError):
    """Raised when NewsAPI returns a response with status='error'."""
    def __init__(self, news):
        super().__init__(
            f"Response error:\n"
            f"----- status: {news.get('status', 'error')}\n"
            f"----- code: {news.get('code', 'error code')}\n"
            f"----- message: {news.get('message', 'error message')}\n"
        )
    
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