from app.services.news_feed_service import NewsFeedService


class NewsFeedController:
    def __init__(self, news_feed_service: NewsFeedService):
        self.news_feed_service = news_feed_service

    def fetch(self, progress_callback=None):
        return self.news_feed_service.fetch_latest_news(progress_callback)

    def list_recent(self, limit=20):
        return self.news_feed_service.get_recent_news(limit)

    def auto_analyze(self, user_id):
        success, message, count = self.news_feed_service.auto_analyze_pending(user_id)
        return count
