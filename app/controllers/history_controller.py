from app.services.history_service import HistoryService


class HistoryController:
    def __init__(self, history_service: HistoryService):
        self.history_service = history_service

    def get_history(self, user_id, limit=20):
        return self.history_service.get_user_history(user_id, limit)

    def save(self, user_id, text, score, label, url=None, source_cred=None):
        self.history_service.save(user_id, text, score, label, url, source_cred)
