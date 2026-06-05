class AnalysisRequest:
    def __init__(self, text, url=None, model_name="auto"):
        self.text = (text or "").strip()
        self.url = (url or "").strip()
        self.model_name = model_name or "auto"

    def validate(self):
        errors = {}
        if not self.text and not self.url:
            errors["input"] = "Please enter article text or provide a URL."
        return errors
