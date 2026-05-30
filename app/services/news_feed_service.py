from datetime import datetime, timedelta

from mysql.connector import IntegrityError as MySQLIntegrityError

from app.config.database import get_connection
from app.config.settings import NEWSAPI_AVAILABLE

if NEWSAPI_AVAILABLE:
    from newsapi import NewsApiClient

class NewsFeedService:
    def __init__(self, db_manager=None):
        self.db_manager = db_manager
        self.news_api_key = None  # Set this with a real News API key
        self.news_client = None
    
    def setup_news_api(self, api_key):
        """Setup News API client"""
        if not NEWSAPI_AVAILABLE:
            return False, "NewsAPI module not installed. Install with: pip install newsapi-python"
        try:
            self.news_api_key = api_key
            self.news_client = NewsApiClient(api_key=api_key)
            return True, "News API configured successfully"
        except Exception as e:
            return False, f"Error setting up News API: {str(e)}"
    
    def fetch_latest_news(self, progress_callback=None):
        """Fetch latest news from various sources"""
        try:
            if progress_callback:
                progress_callback(10, "Fetching latest news...")
            
            # Try to use News API if configured
            if self.news_client:
                try:
                    news = self.news_client.get_top_headlines(
                        language='en',
                        page_size=20
                    )
                    
                    if news and news.get('articles'):
                        articles = news['articles']
                        if progress_callback:
                            progress_callback(50, "Processing news articles...")
                        
                        # Store news in database
                        conn = get_connection()
                        cursor = conn.cursor()
                        
                        for i, article in enumerate(articles):
                            if progress_callback:
                                progress = 50 + (i * 40 // len(articles))
                                progress_callback(progress, f"Processing article {i+1}/{len(articles)}")
                            
                            try:
                                cursor.execute("""
                                    INSERT INTO news_feeds
                                    (title, description, url, source, published_at, analysis_status)
                                    VALUES (%s, %s, %s, %s, %s, %s)
                                    ON DUPLICATE KEY UPDATE
                                        title = VALUES(title),
                                        description = VALUES(description),
                                        source = VALUES(source),
                                        published_at = VALUES(published_at),
                                        analysis_status = VALUES(analysis_status)
                                """, (
                                    article['title'],
                                    article['description'],
                                    article['url'],
                                    article['source']['name'],
                                    article['publishedAt'],
                                    'pending'
                                ))
                            except MySQLIntegrityError:
                                pass
                            except Exception as e:
                                print(f"Error processing article: {str(e)}")
                        
                        conn.commit()
                        conn.close()
                        
                        if progress_callback:
                            progress_callback(100, f"Fetched {len(articles)} news articles")
                        
                        return True, len(articles)
                
                except Exception as e:
                    print(f"News API error: {str(e)}")
                    # Fall back to sample data
            
            # Fallback to sample news data
            if progress_callback:
                progress_callback(30, "Using sample news data...")
            
            sample_news = [
                {
                    'title': 'Breaking: Major Economic Policy Changes Announced',
                    'description': 'Government officials announce significant changes to economic policy affecting multiple sectors.',
                    'url': 'https://example-news.com/economic-policy',
                    'source': 'Economic Times',
                    'published_at': datetime.now() - timedelta(hours=2)
                },
                {
                    'title': 'SHOCKING: Miracle Cure Discovered by Local Doctor!',
                    'description': 'You won\'t believe what this doctor discovered that pharmaceutical companies don\'t want you to know!',
                    'url': 'https://fake-news-site.com/miracle-cure',
                    'source': 'Health Secrets Daily',
                    'published_at': datetime.now() - timedelta(hours=1)
                },
                {
                    'title': 'Scientific Research Reveals New Climate Data',
                    'description': 'Peer-reviewed study published in Nature journal shows new insights into climate change patterns.',
                    'url': 'https://science-journal.com/climate-study',
                    'source': 'Science Daily',
                    'published_at': datetime.now() - timedelta(minutes=30)
                }
            ]
            
            if progress_callback:
                progress_callback(50, "Processing sample articles...")
            
            # Store news in database
            conn = get_connection()
            cursor = conn.cursor()
            
            for i, article in enumerate(sample_news):
                if progress_callback:
                    progress = 50 + (i * 40 // len(sample_news))
                    progress_callback(progress, f"Processing article {i+1}/{len(sample_news)}")
                
                try:
                    cursor.execute("""
                        INSERT INTO news_feeds
                        (title, description, url, source, published_at, analysis_status)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON DUPLICATE KEY UPDATE
                            title = VALUES(title),
                            description = VALUES(description),
                            source = VALUES(source),
                            published_at = VALUES(published_at),
                            analysis_status = VALUES(analysis_status)
                    """, (
                        article['title'],
                        article['description'],
                        article['url'],
                        article['source'],
                        article['published_at'],
                        'pending'
                    ))
                except MySQLIntegrityError:
                    pass
                except Exception as e:
                    print(f"Error processing sample article: {str(e)}")
            
            conn.commit()
            conn.close()
            
            if progress_callback:
                progress_callback(100, f"Fetched {len(sample_news)} sample articles")
            
            return True, len(sample_news)
            
        except Exception as e:
            if progress_callback:
                progress_callback(0, f"Error fetching news: {str(e)}")
            return False, 0
    
    def get_recent_news(self, limit=10):
        """Get recent news from database"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT title, description, url, source, published_at, credibility_score, analysis_status
                FROM news_feeds
                ORDER BY published_at DESC
                LIMIT %s
            """, (limit,))
            results = cursor.fetchall()
            conn.close()
            return results
        except Exception as e:
            print(f"Error getting recent news: {str(e)}")
            return []


NewsFeedManager = NewsFeedService
