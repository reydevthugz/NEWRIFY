from app.requests.login_request import LoginRequest
from app.requests.signup_request import SignupRequest
from app.services.auth_service import AuthService
from app.repositories.user_repository import UserRepository


class AuthController:
    def __init__(self, auth_service: AuthService, user_repo=None):
        self.auth_service = auth_service
        self.user_repo = user_repo or UserRepository()

    def login(self, email, password):
        req = LoginRequest(email, password)
        errors = req.validate()
        if errors:
            return False, errors, None
        result = self.auth_service.login(req.email, req.password)
        if not result:
            return False, {"auth": "Invalid username or password"}, None
        return True, {}, result

    def register(self, username, email, password, confirm_password):
        req = SignupRequest(username, email, password, confirm_password)
        errors = req.validate()
        if errors:
            return False, errors, None
        success, user_id = self.auth_service.register(req.username, req.email, req.password)
        if not success:
            return False, {"auth": "Username or email already exists"}, None
        return True, {}, user_id

    def logout(self, user_id, username):
        if user_id:
            self.auth_service.log_action(user_id, "logout", f"User {username} logged out")

    def update_theme(self, user_id, theme):
        self.user_repo.update_theme(user_id, theme)

    def log_action(self, user_id, action, details=""):
        self.auth_service.log_action(user_id, action, details)
