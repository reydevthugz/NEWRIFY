import time

from mysql.connector import Error as MySQLError
from mysql.connector import IntegrityError as MySQLIntegrityError

from app.config.database import get_connection


class UserRepository:
    def create(self, username, email, password_hash, role="user"):
        max_retries = 3
        for attempt in range(max_retries):
            conn = None
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO users (username, email, password_hash, role) VALUES (%s, %s, %s, %s)",
                    (username, email, password_hash, role),
                )
                conn.commit()
                return True, cursor.lastrowid
            except MySQLIntegrityError:
                return False, None
            except MySQLError as e:
                if attempt < max_retries - 1:
                    time.sleep(1)
                else:
                    print(f"User create failed: {e}")
                    return False, None
            finally:
                if conn:
                    conn.close()

    def authenticate(self, username, password_hash):
        conn = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, role, theme_preference, is_active
                FROM users WHERE (username = %s OR email = %s) AND password_hash = %s
                """,
                (username, username, password_hash),
            )
            result = cursor.fetchone()
            if result and result[3]:
                cursor.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = %s", (result[0],))
                conn.commit()
            return result
        finally:
            if conn:
                conn.close()

    def update_theme(self, user_id, theme):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET theme_preference = %s WHERE id = %s", (theme, user_id))
            conn.commit()
        finally:
            conn.close()

    def get_all(self):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, username, email, role, created_at, last_login, is_active FROM users ORDER BY created_at DESC"
            )
            return cursor.fetchall()
        finally:
            conn.close()

    def update_status(self, user_id, is_active):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET is_active = %s WHERE id = %s", (1 if is_active else 0, user_id))
            conn.commit()
        finally:
            conn.close()

    def get_profile(self, user_id):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT username, email, role, created_at, last_login FROM users WHERE id = %s",
                (user_id,),
            )
            return cursor.fetchone()
        finally:
            conn.close()

    def count_active(self):
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM users WHERE is_active = 1")
            return cursor.fetchone()[0]
        finally:
            conn.close()
