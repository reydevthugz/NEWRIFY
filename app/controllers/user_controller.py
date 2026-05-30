from app.services.user_service import UserService


class UserController:
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    def list_users(self):
        return self.user_service.get_all_users()

    def toggle_status(self, user_id, current_status):
        self.user_service.update_status(user_id, not current_status)
