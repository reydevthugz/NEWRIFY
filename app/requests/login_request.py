class LoginRequest:
    def __init__(self, email, password):
        self.email = (email or "").strip()
        self.password = password or ""

    def validate(self):
        errors = {}
        if not self.email:
            errors["email"] = "Email or username is required."
        if not self.password:
            errors["password"] = "Password is required."
        return errors
