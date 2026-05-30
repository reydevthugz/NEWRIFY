from app.utils.validators import validate_email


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


class AnalysisRequest:
    def __init__(self, text, url=None):
        self.text = (text or "").strip()
        self.url = (url or "").strip()

    def validate(self):
        errors = {}
        if not self.text and not self.url:
            errors["input"] = "Please enter article text or provide a URL."
        return errors


class KaggleSettingsRequest:
    def __init__(self, username, key):
        self.username = (username or "").strip()
        self.key = (key or "").strip()

    def validate(self):
        errors = {}
        if not self.username or not self.key:
            errors["kaggle"] = "Please fill in both Kaggle fields."
        return errors


class NewsSettingsRequest:
    def __init__(self, api_key):
        self.api_key = (api_key or "").strip()

    def validate(self):
        errors = {}
        if not self.api_key:
            errors["news"] = "Please enter API key."
        return errors
