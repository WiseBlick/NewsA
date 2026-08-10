import logging

import requests
from deep_translator import MyMemoryTranslator

import config
from cli import exceptions
from models import NewsArticle

logger = logging.getLogger(__name__)


class TranslatorService:
    """
    Service class for translating news articles using MyMemoryTranslator.
    """


    def __init__(self) -> None:
        self.translator = MyMemoryTranslator(
            source='english',
            target='ukrainian',
            mail=config.MAIL
        )
    
    def translate_by_key(
            self, news: list[NewsArticle], keys: str | list[str]
    ) -> tuple[list[NewsArticle], int]:
        """
        Translate values of one or multiple keys in all articles 
        and return updated news with character count.
        """
        if isinstance(keys, str):
            keys = [keys]

        chars_count: int = 0

        for key in keys:
            values = [
                getattr(article, key, "") or "" 
                for article in news
            ]
            try:
                chars_count += sum(len(v) for v in values)

                translated_values = self.translator.translate_batch(values)

            except requests.exceptions.RequestException as e:
                logger.warning(
                    "Translation request failed: %s",
                    e
                )
                return news, 0
            except (TypeError, ValueError) as e:
                logger.warning(
                    "Invalid translation data: %s",
                    e
                )
                return news, 0
            except Exception as e:
                logger.exception(
                    "Unexpected translation error"
                )
                raise exceptions.TranslationError(str(e)) from e
            
            for article, translated in zip(news, translated_values):
                setattr(article, key, translated)

        return news, chars_count
