from app.services.export_service import ExportService


class ExportController:
    def __init__(self, export_service: ExportService):
        self.export_service = export_service

    def export_pdf(self, user_id, filename):
        return self.export_service.export_analysis_history_pdf(user_id, filename)

    def export_csv(self, user_id, filename):
        return self.export_service.export_analysis_history_csv(user_id, filename)
