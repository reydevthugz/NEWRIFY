from app.repositories.log_repository import LogRepository


class LogService:
    def __init__(self, log_repo=None):
        self.log_repo = log_repo or LogRepository()

    def log(self, user_id, action, details=""):
        self.log_repo.log(user_id, action, details)
