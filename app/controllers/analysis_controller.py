from app.requests.analysis_request import AnalysisRequest
from app.services.analysis_service import AnalysisService


class AnalysisController:
    def __init__(self, analysis_service: AnalysisService):
        self.analysis_service = analysis_service

    def analyze(self, user_id, text, url, model_name="auto"):
        req = AnalysisRequest(text, url, model_name)
        errors = req.validate()
        if errors:
            return False, list(errors.values())[0], None
        return self.analysis_service.analyze(user_id, req.text or None, req.url or None, req.model_name)
