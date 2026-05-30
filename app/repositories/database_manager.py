"""Database facade delegating to repositories (backward-compatible API for views)."""

from app.config.database import get_connection, init_database
from app.config.settings import EXPORTS_DIR
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.log_repository import LogRepository
from app.repositories.user_repository import UserRepository


class DatabaseManager:
    REQUIRED_TABLES = (
        "users",
        "analysis_history",
        "news_sources",
        "news_feeds",
        "system_logs",
    )

    def __init__(self):
        self.exports_dir = str(EXPORTS_DIR)
        self._users = UserRepository()
        self._analysis = AnalysisRepository()
        self._logs = LogRepository()
        init_database()

    def get_connection(self):
        return get_connection()

    def init_database(self):
        init_database()

    def create_user(self, username, email, password_hash, role="user"):
        return self._users.create(username, email, password_hash, role)

    def authenticate_user(self, username, password_hash):
        return self._users.authenticate(username, password_hash)

    def update_theme_preference(self, user_id, theme):
        self._users.update_theme(user_id, theme)

    def get_user_history(self, user_id, limit=20):
        return self._analysis.get_by_user(user_id, limit)

    def save_analysis(self, user_id, text_content, prediction_score, prediction_label, source_url=None, source_credibility=None):
        self._analysis.save(user_id, text_content, prediction_score, prediction_label, source_url, source_credibility)

    def get_all_users(self):
        return self._users.get_all()

    def update_user_status(self, user_id, is_active):
        self._users.update_status(user_id, is_active)

    def log_action(self, user_id, action, details=""):
        self._logs.log(user_id, action, details)

    def get_system_stats(self):
        return {
            "active_users": self._users.count_active(),
            "total_analyses": self._analysis.count_all(),
            "recent_analyses": self._analysis.count_recent_24h(),
        }

    def get_user_profile(self, user_id):
        return self._users.get_profile(user_id)
