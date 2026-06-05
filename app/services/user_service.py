class UserService:
    def __init__(self, user_repo=None, analysis_repo=None):
        from app.repositories.analysis_repository import AnalysisRepository
        from app.repositories.user_repository import UserRepository
        self.user_repo = user_repo or UserRepository()
        self.analysis_repo = analysis_repo or AnalysisRepository()

    def get_all_users(self):
        return self.user_repo.get_all()

    def update_status(self, user_id, is_active):
        self.user_repo.update_status(user_id, is_active)

    def get_system_stats(self):
        return {
            "active_users": self.user_repo.count_active(),
            "total_analyses": self.analysis_repo.count_all(),
            "recent_analyses": self.analysis_repo.count_recent_24h(),
        }

    def get_user_history(self, user_id, limit=20):
        return self.analysis_repo.get_by_user(user_id, limit)
