from mysql.connector import IntegrityError as MySQLIntegrityError

from app.config.database import get_connection


class NewsFeedRepository:
    UPSERT_SQL = """
        INSERT INTO news_feeds (title, description, url, source, published_at, analysis_status)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            title = VALUES(title), description = VALUES(description),
            source = VALUES(source), published_at = VALUES(published_at),
            analysis_status = VALUES(analysis_status)
    """

    def upsert_article(self, title, description, url, source, published_at, status="pending"):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(self.UPSERT_SQL, (title, description, url, source, published_at, status))
            conn.commit()
        except MySQLIntegrityError:
            pass
        finally:
            conn.close()

    def upsert_many(self, articles):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            for article in articles:
                try:
                    cursor.execute(self.UPSERT_SQL, article)
                except MySQLIntegrityError:
                    pass
            conn.commit()
        finally:
            conn.close()

    def get_recent(self, limit=10):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT title, description, url, source, published_at, credibility_score, analysis_status
                FROM news_feeds ORDER BY published_at DESC LIMIT %s
                """,
                (limit,),
            )
            return cursor.fetchall()
        finally:
            conn.close()

    def get_pending(self):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, title, description, url, source FROM news_feeds
                WHERE analysis_status = 'pending' ORDER BY published_at DESC
                """
            )
            return cursor.fetchall()
        finally:
            conn.close()

    def mark_analyzed(self, article_id, credibility_score):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE news_feeds SET credibility_score = %s, analysis_status = 'analyzed' WHERE id = %s",
                (credibility_score, article_id),
            )
            conn.commit()
        finally:
            conn.close()
