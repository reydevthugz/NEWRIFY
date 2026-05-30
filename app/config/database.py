import time

import mysql.connector
from mysql.connector import Error as MySQLError

from app.config.settings import (
    DB_HOST,
    DB_NAME,
    DB_PASSWORD,
    DB_PORT,
    DB_USER,
    EXPORTS_DIR,
    REQUIRED_TABLES,
)
from app.utils.security import hash_password


def get_connection():
    max_retries = 3
    retry_delay = 1
    for attempt in range(max_retries):
        try:
            return mysql.connector.connect(
                host=DB_HOST,
                port=DB_PORT,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME,
                autocommit=False,
            )
        except MySQLError as e:
            if attempt < max_retries - 1:
                print(f"Database connection attempt {attempt + 1} failed: {str(e)}")
                time.sleep(retry_delay)
            else:
                print(f"Database connection failed after {max_retries} attempts: {str(e)}")
                raise


def init_database():
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(255) UNIQUE NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                role VARCHAR(50) DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP NULL,
                theme_preference VARCHAR(50) DEFAULT 'light',
                is_active TINYINT(1) DEFAULT 1
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                text_content TEXT NOT NULL,
                prediction_score FLOAT,
                prediction_label VARCHAR(255),
                model_used VARCHAR(255),
                source_url TEXT,
                source_credibility FLOAT,
                confidence_score FLOAT,
                analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS news_sources (
                id INT AUTO_INCREMENT PRIMARY KEY,
                domain VARCHAR(255) UNIQUE NOT NULL,
                credibility_score FLOAT DEFAULT 50.0,
                bias_rating VARCHAR(50) DEFAULT 'unknown',
                verification_count INT DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS news_feeds (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                url VARCHAR(512) UNIQUE NOT NULL,
                source VARCHAR(255),
                published_at TIMESTAMP NULL,
                credibility_score FLOAT,
                analysis_status VARCHAR(50) DEFAULT 'pending',
                fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                action VARCHAR(255) NOT NULL,
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        cursor.execute(
            "SELECT id FROM users WHERE username = %s OR email = %s",
            ("admin", "admin@newrify.com"),
        )
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO users (username, email, password_hash, role) VALUES (%s, %s, %s, %s)",
                ("admin", "admin@newrify.com", hash_password("admin123"), "admin"),
            )
        conn.commit()
    finally:
        conn.close()


def test_db_connection():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DATABASE()")
        db_name = cursor.fetchone()[0]
        cursor.execute("SHOW TABLES")
        existing = {row[0].lower() for row in cursor.fetchall()}
        missing = [t for t in REQUIRED_TABLES if t not in existing]
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = %s", ("admin",))
        admin_exists = cursor.fetchone()[0] > 0
        conn.close()
        print(f"[DB] Connected to MySQL database: {db_name}")
        if missing:
            print(f"[DB] WARNING: Missing tables: {', '.join(missing)}")
        else:
            print("[DB] All required tables exist")
        print(f"[DB] Default admin account ready: {admin_exists}")
        return not missing
    except MySQLError as e:
        print(f"[DB] Connection failed: {e}")
        return False
