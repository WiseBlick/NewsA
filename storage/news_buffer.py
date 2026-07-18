from models import NewsArticle


class NewsBuffer:


    def __init__(self):
        self.news: list[NewsArticle] = []

    def add_articles(self, news: list[NewsArticle]):
        """Scenario of adding new article in buffer"""
        self.news.extend(news)

    def clear_buffer(self):
        """Clear buffer from old article"""
        self.news= []

    def get_page(
        self,
        current_page: int,
        user_pagesize: int
    ) -> list[NewsArticle]:
        """Get right range of article from buffer"""
        end_list = current_page * user_pagesize
        start_list = end_list - user_pagesize
        return self.news[start_list:end_list]