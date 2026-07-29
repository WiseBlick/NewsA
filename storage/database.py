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
    
    def __init__(self, db_path: str) -> None:
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.create_table()
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        logging.info(
            "Connected to database: %s",
            Path(db_path).resolve()
        )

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

    def save_news_to_db(self, news: list[NewsArticle]) -> dict[str, int]:
        """Insert normalized news articles from buffer into the database."""
        news_summary: dict[str, int] = {
            "added_news": 0,
            "skipped_news": 0,
        }
        query_news: str = '''
            INSERT INTO saved_news (
                source_id, source_name, author, published_at, category, title,
                description, content, count_char, url, image_url, timestamp
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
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
                news_summary["added_news"] += 1
            except sqlite3.Error as e:
                news_summary["skipped_news"] += 1
                logging.warning(
                    "Failed to save article '%s': %s",
                    article.title,
                    e
                )
        self.conn.commit()
        
        return news_summary
    
    def get_news_from_db(self) -> list[NewsArticle]:
        """
        Retrieve all saved news articles from the database 
        as a list of dictionaries.
        """
        news = []
        self.cursor.execute("SELECT * FROM saved_news")
        news_data = self.cursor.fetchall()
        for values in news_data:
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
            
            news.append(article) 
        return news
    
    def delete_saved_news(self) -> None:
        """
        Delete all saved news from the database
        and reset AUTOINCREMENT counter.
        """

        try:
            self.cursor.execute("DELETE FROM saved_news")
            self.cursor.execute(
                "DELETE FROM sqlite_sequence WHERE name='saved_news'"
            )
            self.conn.commit()
            self.cursor.execute("VACUUM")
            self.conn.commit()
            logging.info("All saved news deleted and AUTOINCREMENT reset.")
            return
        except sqlite3.Error as e:
            logging.warning("Error deleting saved news: %s", e)
            return
    
       