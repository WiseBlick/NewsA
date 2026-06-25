import sqlite3
import logging
from datetime import datetime


class NewsStorage:

    
    def __init__(self, service, db_name="db/news.db"):
        self.service = service
        self.conn = sqlite3.connect(db_name)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def create_tables(self):
        """Create if not exist all table that neaded"""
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

    def save_news(self):
        """Save news in database from cache"""
        added_news = 0
        skipped_news = 0
        query_news = '''
            INSERT INTO saved_news (
                source_id, source_name, author, published_at, category, title,
                description, content, count_char, url, image_url, timestamp
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
        news = self.service.cache.get_data_from_cache()
        news = self.service.news_normalization(news)
        for article in news:
            try:
                self.cursor.execute(query_news, (
                    article["source_id"], article["source_name"], 
                    article["author"], article["published_at"], 
                    article["category"], article["title"], 
                    article["description"], article["content"], 
                    article["count_char"], article["url"], 
                    article["image_url"], self.created_at
                ))
                added_news += 1
            except Exception as e:
                self.conn.rollback()
                skipped_news += 1
                logging.warning(f"Error when save: {e}")
        self.conn.commit()
        
        return added_news, skipped_news
    
    def get_saved_news(self):
        """Get all saved news from database"""
        self.cursor.execute("SELECT * FROM saved_news")
        news = self.cursor.fetchall()
        self.service.total_results = len(news)
        news_dicts = [dict(row) for row in news]
        return news_dicts
    
    def delete_saved_news(self):
        """Delet all saved news from database"""
        try:
            self.cursor.execute("DELETE FROM saved_news")
            self.cursor.execute("VACUUM")
            self.cursor.execute("DELETE FROM sqlite_sequence WHERE name='saved_news'")
            self.conn.commit()
            return True
        except:
            return False
    
       