from app.config.database import test_db_connection
from app.controllers.auth_controller import AuthController
from app.controllers.export_controller import ExportController
from app.controllers.settings_controller import SettingsController
from app.controllers.user_controller import UserController
from app.repositories.database_manager import DatabaseManager
from app.services.auth_service import AuthService
from app.services.export_service import ExportService
from app.services.kaggle_dataset_service import KaggleDatasetService
from app.services.ml_service import MLService
from app.services.news_feed_service import NewsFeedService
from app.services.history_service import HistoryService
from app.services.log_service import LogService
from app.services.settings_service import SettingsService
from app.services.source_credibility_service import SourceCredibilityService
from app.services.user_service import UserService


class AppContainer:
    """Wires repositories, services, and controllers for the Flet app."""

    def __init__(self):
        self.db_manager = DatabaseManager()
        test_db_connection()

        self.auth_service = AuthService()
        self.user_service = UserService()
        self.history_service = HistoryService()
        self.log_service = LogService()
        self.ml_service = MLService()
        self.kaggle_service = KaggleDatasetService()
        self.news_service = NewsFeedService(self.db_manager)
        self.export_service = ExportService(self.db_manager)
        self.source_service = SourceCredibilityService()
        self.settings_service = SettingsService(self.kaggle_service, self.news_service)

        self.auth_controller = AuthController(self.auth_service)
        self.user_controller = UserController(self.user_service)
        self.export_controller = ExportController(self.export_service)
        self.settings_controller = SettingsController(self.settings_service)

        # Aliases used by legacy view code
        self.ml_manager = self.ml_service
        self.kaggle_manager = self.kaggle_service
        self.news_manager = self.news_service
        self.export_manager = self.export_service
