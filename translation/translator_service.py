import logging
import config
from deep_translator import MyMemoryTranslator

class FreeTranslator:
    def __init__(self):
        self.translator = MyMemoryTranslator(
            source='english',
            target='ukrainian',
            mail=config.MAIL
        )
    
    def translate_by_key(self, news: dict, keys: str | list[str]) -> tuple[dict, int]:
        """Translate values of a given key in all articles."""
        if isinstance(keys, str):
            keys = [keys]
        chars_count = 0
        for key in keys:
            values = [article.get(key, "") or "" for article in news["articles"]]
            chars_count += sum(len(v) for v in values)

            try:
                translated_values = self.translator.translate_batch(values)
            except Exception as e:
                logging.error(f"Translation failed! Returning original text. Error: {e}")
                translated_values = values

            for i, translated in enumerate(translated_values):
                news["articles"][i][key] = translated

        return news, chars_count
