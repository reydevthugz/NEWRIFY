from app.requests.auth_request import LoginRequest, SignupRequest
from app.services.auth_service import AuthService


class AuthController:
    def __init__(self, auth_service: AuthService):
        self.auth_service = auth_service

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
