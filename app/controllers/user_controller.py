from datetime import datetime

from app.services.user_service import UserService


class UserController:
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    def get_dashboard_data(self, user_id, history_limit=100):
        stats = self.user_service.get_system_stats()
        history = self.user_service.get_user_history(user_id, history_limit)
        if history:
            scores = [record[1] for record in history]
            avg_score = sum(scores) / len(scores)
            fake_count = sum(1 for record in history if "fake" in record[2].lower())
            real_count = sum(1 for record in history if "real" in record[2].lower())
            uncertain_count = len(history) - fake_count - real_count
            recent_scores = [
                record[1] for record in history
                if (datetime.now() - datetime.strptime(str(record[5]), "%Y-%m-%d %H:%M:%S")).days <= 7
            ]
            recent_avg = sum(recent_scores) / len(recent_scores) if recent_scores else 0
            source_scores = [record[4] for record in history if record[4] is not None]
            source_avg = sum(source_scores) / len(source_scores) if source_scores else 0
        else:
            avg_score = fake_count = real_count = uncertain_count = recent_avg = source_avg = 0
        return {
            "stats": stats,
            "history": history,
            "avg_score": avg_score,
            "fake_count": fake_count,
            "real_count": real_count,
            "uncertain_count": uncertain_count,
            "recent_avg": recent_avg,
            "source_avg": source_avg,
        }

    def list_users(self):
        return self.user_service.get_all_users()

    def toggle_status(self, user_id, current_status):
        self.user_service.update_status(user_id, not current_status)
