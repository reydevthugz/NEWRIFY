from app.utils.validators import validate_email


class SignupRequest:
    def __init__(self, username, email, password, confirm_password):
        self.username = (username or "").strip()
        self.email = (email or "").strip()
        self.password = password or ""
        self.confirm_password = confirm_password or ""

    def validate(self):
        errors = {}
        if not self.username:
            errors["username"] = "Full name is required."
        if not self.email:
            errors["email"] = "Email is required."
        elif not validate_email(self.email):
            errors["email"] = "Invalid email format."
        if not self.password:
            errors["password"] = "Password is required."
        elif len(self.password) < 6:
            errors["password"] = "Password must be at least 6 characters."
        if self.password != self.confirm_password:
            errors["confirm_password"] = "Passwords do not match."
        return errors
