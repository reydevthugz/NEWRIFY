from app.config.database import get_connection


class AnalysisRepository:
    def save(self, user_id, text_content, prediction_score, prediction_label, source_url=None, source_credibility=None):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO analysis_history
                (user_id, text_content, prediction_score, prediction_label, source_url, source_credibility)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (user_id, text_content, prediction_score, prediction_label, source_url, source_credibility),
            )
            conn.commit()
        finally:
            conn.close()

    def get_by_user(self, user_id, limit=20):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT text_content, prediction_score, prediction_label,
                       source_url, source_credibility, analyzed_at
                FROM analysis_history WHERE user_id = %s
                ORDER BY analyzed_at DESC LIMIT %s
                """,
                (user_id, limit),
            )
            return cursor.fetchall()
        finally:
            conn.close()

    def count_all(self):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM analysis_history")
            return cursor.fetchone()[0]
        finally:
            conn.close()

    def count_recent_24h(self):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT COUNT(*) FROM analysis_history WHERE analyzed_at > DATE_SUB(NOW(), INTERVAL 24 HOUR)"
            )
            return cursor.fetchone()[0]
        finally:
            conn.close()

    def get_export_pdf_rows(self, user_id):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT ah.text_content, ah.prediction_score, ah.prediction_label,
                       ah.model_used, ah.source_url, ah.source_credibility,
                       ah.analyzed_at, u.username
                FROM analysis_history ah
                JOIN users u ON ah.user_id = u.id
                WHERE ah.user_id = %s ORDER BY ah.analyzed_at DESC
                """,
                (user_id,),
            )
            return cursor.fetchall()
        finally:
            conn.close()

    def get_export_csv_rows(self, user_id):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT ah.id, ah.text_content, ah.prediction_score, ah.prediction_label,
                       ah.model_used, ah.source_url, ah.source_credibility, ah.analyzed_at,
                       u.username, u.email,
                       CASE WHEN ah.prediction_score >= 70 THEN 'High'
                            WHEN ah.prediction_score >= 40 THEN 'Medium' ELSE 'Low' END,
                       CASE WHEN ah.source_credibility >= 70 THEN 'High'
                            WHEN ah.source_credibility >= 40 THEN 'Medium' ELSE 'Low' END
                FROM analysis_history ah JOIN users u ON ah.user_id = u.id
                WHERE ah.user_id = %s ORDER BY ah.analyzed_at DESC
                """,
                (user_id,),
            )
            return cursor.fetchall()
        finally:
            conn.close()

    def get_by_id_with_news(self, analysis_id):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT a.*, u.username, n.title as news_title, n.url as news_url
                FROM analysis_history a
                LEFT JOIN users u ON a.user_id = u.id
                LEFT JOIN news_feeds n ON a.source_url = n.url
                WHERE a.id = %s
                """,
                (analysis_id,),
            )
            return cursor.fetchone()
        finally:
            conn.close()

    def get_all_with_news(self):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT a.*, u.username, n.title as news_title, n.url as news_url
                FROM analysis_history a
                LEFT JOIN users u ON a.user_id = u.id
                LEFT JOIN news_feeds n ON a.source_url = n.url
                ORDER BY a.analyzed_at DESC
                """
            )
            return cursor.fetchall()
        finally:
            conn.close()
