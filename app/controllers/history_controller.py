from app.repositories.analysis_repository import AnalysisRepository


class HistoryController:
    def __init__(self, analysis_repo=None):
        self.analysis_repo = analysis_repo or AnalysisRepository()

    def get_user_history(self, user_id, limit=20):
        return self.analysis_repo.get_by_user(user_id, limit)
