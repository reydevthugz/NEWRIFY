from app.config.database import get_connection


class NewsSourceRepository:
    def get_credibility(self, domain):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT credibility_score FROM news_sources WHERE domain = %s", (domain,))
            row = cursor.fetchone()
            return row[0] if row else None
        finally:
            conn.close()
