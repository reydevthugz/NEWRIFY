from app.services.kaggle_dataset_service import KaggleDatasetService
from app.services.log_service import LogService
from app.services.ml_service import MLService


class ModelsController:
    def __init__(self, ml_service: MLService, kaggle_service: KaggleDatasetService, log_service: LogService):
        self.ml_service = ml_service
        self.kaggle_service = kaggle_service
        self.log_service = log_service

    def ensure_loaded(self):
        return self.ml_service.load_models()

    def train_models(self, user_id, progress_callback=None):
        success, df = self.kaggle_service.download_dataset(progress_callback)
        if not success:
            return False, "Dataset preparation failed"
        ml_success = self.ml_service.train_models(df, progress_callback)
        if ml_success and user_id:
            self.log_service.log(user_id, "model_training", "Successfully trained ML models")
        return ml_success, None if ml_success else "Model training failed"

    def get_performances(self):
        return self.ml_service.model_performances, self.ml_service.best_model

    @property
    def is_trained(self):
        return self.ml_service.is_trained

    @property
    def ml(self):
        return self.ml_service

    def predict(self, text, model_name=None):
        return self.ml_service.predict(text, model_name)

    def load_models(self):
        return self.ml_service.load_models()
