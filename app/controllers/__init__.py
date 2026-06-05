from dataclasses import dataclass

from app.controllers.admin_controller import AdminController
from app.controllers.analysis_controller import AnalysisController
from app.controllers.auth_controller import AuthController
from app.controllers.export_controller import ExportController
from app.controllers.history_controller import HistoryController
from app.controllers.models_controller import ModelsController
from app.controllers.news_feed_controller import NewsFeedController
from app.controllers.settings_controller import SettingsController
from app.controllers.user_controller import UserController


@dataclass
class Controllers:
    auth: AuthController
    analysis: AnalysisController
    history: HistoryController
    export: ExportController
    user: UserController
    admin: AdminController
    settings: SettingsController
    models: ModelsController
    news_feed: NewsFeedController
