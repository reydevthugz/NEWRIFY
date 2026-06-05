from app.services.export_service import ExportService
from app.services.log_service import LogService


class ExportController:
    def __init__(self, export_service: ExportService, log_service: LogService):
        self.export_service = export_service
        self.log_service = log_service

    def export_pdf(self, user_id, filename):
        success, result = self.export_service.export_analysis_history_pdf(user_id, filename)
        if success:
            self.log_service.log(user_id, "export", f"Exported analysis history to PDF: {filename}")
        return success, result

    def export_csv(self, user_id, filename):
        success, result = self.export_service.export_analysis_history_csv(user_id, filename)
        if success:
            self.log_service.log(user_id, "export", f"Exported analysis history to CSV: {filename}")
        return success, result
