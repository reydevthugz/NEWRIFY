class SettingsService:
    def __init__(self, kaggle_service=None, news_service=None):
        self.kaggle_service = kaggle_service
        self.news_service = news_service

    def save_kaggle(self, username, key):
        return self.kaggle_service.setup_kaggle_credentials(username, key)

    def save_news_api(self, api_key):
        return self.news_service.setup_news_api(api_key)
