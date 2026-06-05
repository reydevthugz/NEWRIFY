from app.requests.settings_request import KaggleSettingsRequest, NewsSettingsRequest
from app.services.log_service import LogService
from app.services.settings_service import SettingsService


class SettingsController:
    def __init__(self, settings_service: SettingsService, log_service: LogService):
        self.settings_service = settings_service
        self.log_service = log_service

    def save_kaggle(self, user_id, username, key):
        req = KaggleSettingsRequest(username, key)
        errors = req.validate()
        if errors:
            return False, list(errors.values())[0]
        success, message = self.settings_service.save_kaggle(username, key)
        if success and user_id:
            self.log_service.log(user_id, "settings", "Updated Kaggle API credentials")
        return success, message

    def save_news(self, user_id, api_key):
        req = NewsSettingsRequest(api_key)
        errors = req.validate()
        if errors:
            return False, list(errors.values())[0]
        success, message = self.settings_service.save_news_api(api_key)
        if success and user_id:
            self.log_service.log(user_id, "settings", "Updated News API credentials")
        return success, message
