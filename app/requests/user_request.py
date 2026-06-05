class UserStatusRequest:
    def __init__(self, user_id, current_status):
        self.user_id = user_id
        self.current_status = current_status

    def validate(self):
        errors = {}
        if not self.user_id:
            errors["user_id"] = "User id is required."
        return errors
