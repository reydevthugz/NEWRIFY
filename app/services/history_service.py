from app.repositories.analysis_repository import AnalysisRepository


class HistoryService:
    def __init__(self, analysis_repo=None):
        self.analysis_repo = analysis_repo or AnalysisRepository()

    def save(self, user_id, text, score, label, url=None, source_cred=None):
        self.analysis_repo.save(user_id, text, score, label, url, source_cred)

    def get_user_history(self, user_id, limit=20):
        return self.analysis_repo.get_by_user(user_id, limit)
