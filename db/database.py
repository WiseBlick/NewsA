import sqlite3
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

from models import NewsArticle

class NewsStorage:
    """
    Storage class for managing news data in SQLite database.
    Provides methods to create tables, insert, update, and query news articles.
    """
    
    def __init__(self, service: object, db_name: str = "db/news.db") -> None:
        self.service = service
        self.conn = sqlite3.connect(db_name)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.create_table()
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        logging.info(f"Connected to database: {Path(db_name).resolve()}")

    def create_table(self) -> None:
        """Create required table in the database if it do not exist."""
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS saved_news (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_id TEXT,
                source_name TEXT,
                author TEXT,
                published_at TEXT,
                category TEXT,
                title TEXT,
                description TEXT,
                content TEXT,
                count_char INTEGER,
                url TEXT,
                image_url TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()
        logging.info("Table 'saved_news' ensured in database.")

    def save_news(self) -> tuple[int, int]:
        """Insert normalized news articles from cache into the database."""
        added_news: int = 0
        skipped_news: int = 0
        query_news: str = '''
            INSERT INTO saved_news (
                source_id, source_name, author, published_at, category, title,
                description, content, count_char, url, image_url, timestamp
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
        news = self.service.cache.get_data_from_cache()
        news = self.service.normalize_articles(news)
        for article in news:
            try:
                self.cursor.execute(query_news, (
                    article.source_id, article.source_name, 
                    article.author, article.published_at, 
                    article.category, article.title, 
                    article.description, article.content, 
                    article.count_char, article.url, 
                    article.image_url, self.created_at
                ))
                added_news += 1
            except Exception as e:
                skipped_news += 1
                logging.warning(f"Error when save: {e}")
        self.conn.commit()
        
        return added_news, skipped_news
    
    def get_saved_news(self) -> list[NewsArticle]:
        """
        Retrieve all saved news articles from the database 
        as a list of dictionaries.
        """
        news_data = []
        self.cursor.execute("SELECT * FROM saved_news")
        news = self.cursor.fetchall()
        self.service.total_results = len(news)
        for values in news:
            article = NewsArticle(
                    source_id=values["source_id"],
                    source_name=values["source_name"],
                    author=values["author"],
                    published_at=values["published_at"],
                    category=values["category"],
                    title=values["title"],
                    description=values["description"],
                    content=values["content"],
                    count_char=values["count_char"],
                    url=values["url"],
                    image_url=values["image_url"],
                )     
            
            news_data.append(article) 
        return news_data
    
    def delete_saved_news(self) -> bool:
        """
        Delete all saved news from the database
        and reset AUTOINCREMENT counter.
        """

        try:
            self.cursor.execute("DELETE FROM saved_news")
            self.cursor.execute("VACUUM")
            self.cursor.execute("DELETE FROM sqlite_sequence WHERE name='saved_news'")
            self.conn.commit()
            logging.info("All saved news deleted and AUTOINCREMENT reset.")
            return True
        except Exception as e:
            logging.warning(f"Error deleting saved news: {e}")
            return False
    
       