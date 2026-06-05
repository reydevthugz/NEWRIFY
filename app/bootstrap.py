from app.config.database import init_database, test_db_connection
from app.controllers import Controllers
from app.controllers.admin_controller import AdminController
from app.controllers.analysis_controller import AnalysisController
from app.controllers.auth_controller import AuthController
from app.controllers.export_controller import ExportController
from app.controllers.history_controller import HistoryController
from app.controllers.models_controller import ModelsController
from app.controllers.news_feed_controller import NewsFeedController
from app.controllers.settings_controller import SettingsController
from app.controllers.user_controller import UserController
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.log_repository import LogRepository
from app.repositories.news_feed_repository import NewsFeedRepository
from app.repositories.user_repository import UserRepository
from app.services.analysis_service import AnalysisService
from app.services.auth_service import AuthService
from app.services.export_service import ExportService
from app.services.history_service import HistoryService
from app.services.kaggle_dataset_service import KaggleDatasetService
from app.services.log_service import LogService
from app.services.ml_service import MLService
from app.services.news_feed_service import NewsFeedService
from app.services.settings_service import SettingsService
from app.services.source_credibility_service import SourceCredibilityService
from app.services.user_service import UserService


class AppContainer:
    """Wires repositories, services, and controllers for the Flet app."""

    def __init__(self):
        init_database()
        test_db_connection()

        user_repo = UserRepository()
        analysis_repo = AnalysisRepository()
        log_repo = LogRepository()
        news_feed_repo = NewsFeedRepository()

        auth_service = AuthService(user_repo, log_repo)
        user_service = UserService(user_repo, analysis_repo)
        history_service = HistoryService(analysis_repo)
        log_service = LogService(log_repo)
        ml_service = MLService()
        kaggle_service = KaggleDatasetService()
        analysis_service = AnalysisService(ml_service, SourceCredibilityService(), analysis_repo)
        news_feed_service = NewsFeedService(news_feed_repo, analysis_service, ml_service)
        export_service = ExportService(analysis_repo)
        settings_service = SettingsService(kaggle_service, news_feed_service)

        self.controllers = Controllers(
            auth=AuthController(auth_service, user_repo),
            analysis=AnalysisController(analysis_service),
            history=HistoryController(history_service),
            export=ExportController(export_service, log_service),
            user=UserController(user_service),
            admin=AdminController(user_service),
            settings=SettingsController(settings_service, log_service),
            models=ModelsController(ml_service, kaggle_service, log_service),
            news_feed=NewsFeedController(news_feed_service),
        )

        self.ml_service = ml_service
        self.kaggle_service = kaggle_service
