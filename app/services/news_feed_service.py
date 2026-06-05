from datetime import datetime, timedelta

from app.config.settings import NEWSAPI_AVAILABLE
from app.repositories.news_feed_repository import NewsFeedRepository
from app.services.analysis_service import AnalysisService
from app.services.ml_service import MLService
from app.services.source_credibility_service import SourceCredibilityService

if NEWSAPI_AVAILABLE:
    from newsapi import NewsApiClient


class NewsFeedService:
    def __init__(self, news_feed_repo=None, analysis_service=None, ml_service=None):
        self.news_feed_repo = news_feed_repo or NewsFeedRepository()
        self.analysis_service = analysis_service
        self.ml_service = ml_service or MLService()
        self.source_service = SourceCredibilityService()
        self.news_api_key = None
        self.news_client = None

    def setup_news_api(self, api_key):
        if not NEWSAPI_AVAILABLE:
            return False, "NewsAPI module not installed. Install with: pip install newsapi-python"
        try:
            self.news_api_key = api_key
            self.news_client = NewsApiClient(api_key=api_key)
            return True, "News API configured successfully"
        except Exception as e:
            return False, f"Error setting up News API: {str(e)}"

    def _store_articles(self, articles, progress_callback=None):
        rows = []
        for article in articles:
            rows.append((
                article["title"],
                article.get("description"),
                article["url"],
                article["source"],
                article.get("published_at"),
                "pending",
            ))
        self.news_feed_repo.upsert_many(rows)
        return len(rows)

    def fetch_latest_news(self, progress_callback=None):
        try:
            if progress_callback:
                progress_callback(10, "Fetching latest news...")
            if self.news_client:
                try:
                    news = self.news_client.get_top_headlines(language="en", page_size=20)
                    if news and news.get("articles"):
                        articles = []
                        for article in news["articles"]:
                            articles.append({
                                "title": article["title"],
                                "description": article.get("description"),
                                "url": article["url"],
                                "source": article["source"]["name"],
                                "published_at": article.get("publishedAt"),
                            })
                        count = self._store_articles(articles, progress_callback)
                        if progress_callback:
                            progress_callback(100, f"Fetched {count} news articles")
                        return True, count
                except Exception as e:
                    print(f"News API error: {str(e)}")
            if progress_callback:
                progress_callback(30, "Using sample news data...")
            sample_news = [
                {
                    "title": "Breaking: Major Economic Policy Changes Announced",
                    "description": "Government officials announce significant changes to economic policy affecting multiple sectors.",
                    "url": "https://example-news.com/economic-policy",
                    "source": "Economic Times",
                    "published_at": datetime.now() - timedelta(hours=2),
                },
                {
                    "title": "SHOCKING: Miracle Cure Discovered by Local Doctor!",
                    "description": "You won't believe what this doctor discovered that pharmaceutical companies don't want you to know!",
                    "url": "https://fake-news-site.com/miracle-cure",
                    "source": "Health Secrets Daily",
                    "published_at": datetime.now() - timedelta(hours=1),
                },
                {
                    "title": "Scientific Research Reveals New Climate Data",
                    "description": "Peer-reviewed study published in Nature journal shows new insights into climate change patterns.",
                    "url": "https://science-journal.com/climate-study",
                    "source": "Science Daily",
                    "published_at": datetime.now() - timedelta(minutes=30),
                },
            ]
            count = self._store_articles(sample_news, progress_callback)
            if progress_callback:
                progress_callback(100, f"Fetched {count} sample articles")
            return True, count
        except Exception as e:
            if progress_callback:
                progress_callback(0, f"Error fetching news: {str(e)}")
            return False, 0

    def get_recent_news(self, limit=10):
        try:
            return self.news_feed_repo.get_recent(limit)
        except Exception as e:
            print(f"Error getting recent news: {str(e)}")
            return []

    def auto_analyze_pending(self, user_id):
        articles = self.news_feed_repo.get_pending()
        if not articles:
            return False, "No new articles to analyze", 0
        analyzed = 0
        for article_id, title, description, url, _source in articles:
            text_to_analyze = f"{title}\n{description}" if description else title
            prediction = self.ml_service.predict(text_to_analyze)
            real_score = prediction.get("real_score", 50.0)
            verdict = prediction.get("verdict", "Uncertain")
            source_score = None
            if url:
                source_score, _ = self.source_service.verify_source(url)
            combined_score = (real_score * 0.7) + (source_score * 0.3) if source_score else real_score
            self.news_feed_repo.mark_analyzed(article_id, combined_score)
            if self.analysis_service:
                self.analysis_service.save_analysis(user_id, text_to_analyze, combined_score, verdict, url, source_score)
            else:
                from app.repositories.analysis_repository import AnalysisRepository
                AnalysisRepository().save(user_id, text_to_analyze, combined_score, verdict, url, source_score)
            analyzed += 1
        return True, None, analyzed


NewsFeedManager = NewsFeedService
