from app.repositories.user_repository import UserRepository
from app.utils.security import hash_password


class AuthService:
    def __init__(self, user_repo=None, log_repo=None):
        from app.repositories.log_repository import LogRepository
        self.user_repo = user_repo or UserRepository()
        self.log_repo = log_repo or LogRepository()

    def register(self, username, email, password):
        return self.user_repo.create(username, email, hash_password(password))

    def login(self, username_or_email, password):
        return self.user_repo.authenticate(username_or_email, hash_password(password))

    def log_action(self, user_id, action, details=""):
        self.log_repo.log(user_id, action, details)
