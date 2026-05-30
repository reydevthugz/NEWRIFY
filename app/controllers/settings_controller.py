from app.requests.auth_request import KaggleSettingsRequest, NewsSettingsRequest
from app.services.settings_service import SettingsService


class SettingsController:
    def __init__(self, settings_service: SettingsService):
        self.settings_service = settings_service

    def save_kaggle(self, username, key):
        req = KaggleSettingsRequest(username, key)
        errors = req.validate()
        if errors:
            return False, list(errors.values())[0]
        return self.settings_service.save_kaggle(username, key)

    def save_news(self, api_key):
        req = NewsSettingsRequest(api_key)
        errors = req.validate()
        if errors:
            return False, list(errors.values())[0]
        return self.settings_service.save_news_api(api_key)
