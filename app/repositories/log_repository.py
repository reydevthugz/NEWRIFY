from app.config.database import get_connection


class LogRepository:
    def log(self, user_id, action, details=""):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO system_logs (user_id, action, details) VALUES (%s, %s, %s)",
                (user_id, action, details),
            )
            conn.commit()
        finally:
            conn.close()
