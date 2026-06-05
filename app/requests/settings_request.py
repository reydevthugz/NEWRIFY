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
