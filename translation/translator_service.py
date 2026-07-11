import logging
from deep_translator import MyMemoryTranslator
from typing import Any

import config
from models import NewsArticle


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
            chars_count += sum(len(v) for v in values)

            try:
                translated_values = self.translator.translate_batch(values)
                logging.info(
                    "Translated %s values for key '%s'.",
                    len(values),
                    key
                )
            except Exception as e:
                logging.error(
                    "Translation failed! Returning original text. Error: %s",
                    e
                )
                translated_values = values

            for i, translated in enumerate(translated_values):
                setattr(news[i], key, translated)

        return news, chars_count
