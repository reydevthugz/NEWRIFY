import json
import os

import joblib
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC
from sklearn.feature_extraction.text import TfidfVectorizer

from app.config.settings import MODEL_DIR

class MLService:
    def __init__(self):
        self.models = {}
        self.vectorizers = {}
        self.is_trained = False
        self.model_performances = {}
        self.best_model = None
        self.model_dir = str(MODEL_DIR)
        self.performance_file = os.path.join(self.model_dir, "model_performances.json")
        os.makedirs(self.model_dir, exist_ok=True)
        
        # Define model configurations
        self.model_configs = {
            'logistic_regression': {
                'model': LogisticRegression(random_state=42, max_iter=1000),
                'name': 'Logistic Regression'
            },
            'random_forest': {
                'model': RandomForestClassifier(n_estimators=100, random_state=42),
                'name': 'Random Forest'
            },
            'gradient_boosting': {
                'model': GradientBoostingClassifier(random_state=42),
                'name': 'Gradient Boosting'
            },
            'svm': {
                'model': SVC(probability=True, random_state=42),
                'name': 'Support Vector Machine'
            },
            'naive_bayes': {
                'model': MultinomialNB(),
                'name': 'Naive Bayes'
            }
        }
    
    def train_models(self, df, progress_callback=None):
        """Train multiple ML models and compare performance"""
        try:
            if progress_callback:
                progress_callback(10, "Preparing data...")
            
            # Prepare data
            X = df['content']
            y = df['label']
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            total_models = len(self.model_configs)
            
            for i, (model_name, config) in enumerate(self.model_configs.items()):
                if progress_callback:
                    progress = 20 + (i * 60 // total_models)
                    progress_callback(progress, f"Training {config['name']}...")
                
                # Create pipeline with TF-IDF vectorizer
                pipeline = Pipeline([
                    ('tfidf', TfidfVectorizer(max_features=5000, stop_words='english', lowercase=True)),
                    ('classifier', config['model'])
                ])
                
                # Train model
                pipeline.fit(X_train, y_train)
                
                # Evaluate model
                y_pred = pipeline.predict(X_test)
                accuracy = accuracy_score(y_test, y_pred)
                
                # Cross-validation score
                cv_scores = cross_val_score(pipeline, X_train, y_train, cv=5)
                
                # Store model and performance
                self.models[model_name] = pipeline
                self.model_performances[model_name] = {
                    'accuracy': accuracy,
                    'cv_mean': cv_scores.mean(),
                    'cv_std': cv_scores.std(),
                    'name': config['name']
                }
                
                # Save model
                model_path = os.path.join(self.model_dir, f"{model_name}.pkl")
                joblib.dump(pipeline, model_path)
            
            # Find best model
            best_model_name = max(self.model_performances.keys(), 
                                key=lambda x: self.model_performances[x]['accuracy'])
            self.best_model = best_model_name

            # Persist model performance so "Auto (Best Model)" can be restored on restart
            try:
                with open(self.performance_file, "w", encoding="utf-8") as perf_file:
                    json.dump(
                        {
                            "best_model": self.best_model,
                            "model_performances": self.model_performances,
                        },
                        perf_file,
                        indent=2,
                    )
            except Exception:
                # Non-fatal: predictions can still run using loaded models
                pass
            
            if progress_callback:
                progress_callback(90, "Finalizing models...")
            
            self.is_trained = True
            
            if progress_callback:
                best_acc = self.model_performances[best_model_name]['accuracy']
                progress_callback(100, f"Training complete! Best model: {self.model_performances[best_model_name]['name']} ({best_acc:.2%})")
            
            return True
            
        except Exception as e:
            if progress_callback:
                progress_callback(0, f"Training failed: {str(e)}")
            return False
    
    def load_models(self):
        """Load pre-trained models"""
        try:
            for model_name in self.model_configs.keys():
                model_path = os.path.join(self.model_dir, f"{model_name}.pkl")
                if os.path.exists(model_path):
                    self.models[model_name] = joblib.load(model_path)
            
            if self.models:
                if os.path.exists(self.performance_file):
                    try:
                        with open(self.performance_file, "r", encoding="utf-8") as perf_file:
                            perf_data = json.load(perf_file)
                            self.model_performances = perf_data.get("model_performances", {}) or {}
                            saved_best_model = perf_data.get("best_model")
                            if saved_best_model in self.models:
                                self.best_model = saved_best_model
                    except Exception:
                        self.model_performances = {}

                if not self.best_model:
                    # Fall back to best recorded accuracy among loaded models, then first loaded
                    loaded_performances = {
                        model_name: perf
                        for model_name, perf in self.model_performances.items()
                        if model_name in self.models
                    }
                    if loaded_performances:
                        self.best_model = max(
                            loaded_performances.keys(),
                            key=lambda x: loaded_performances[x].get("accuracy", 0),
                        )
                    else:
                        self.best_model = list(self.models.keys())[0]

                self.is_trained = True
                return True
        except:
            pass
        return False
    
    def predict(self, text, model_name=None):
        """Predict using specified model or best model"""
        if not self.is_trained:
            return {
                "error": "Models not trained",
                "model_name": model_name,
                "predicted_label": None,
                "verdict": "Uncertain - Needs Verification",
                "confidence": 0.0,
                "real_score": 50.0,
                "fake_score": 50.0,
            }
        
        if model_name is None:
            model_name = self.best_model
        
        if model_name not in self.models:
            model_name = list(self.models.keys())[0]
        
        try:
            model = self.models[model_name]

            predicted_class = int(model.predict([text])[0])
            classes = list(getattr(model, "classes_", [0, 1]))

            real_prob = 50.0
            fake_prob = 50.0
            confidence = 0.0

            if hasattr(model, "predict_proba"):
                probabilities = model.predict_proba([text])[0]
                class_prob_map = {int(cls): float(prob) for cls, prob in zip(classes, probabilities)}
                real_prob = class_prob_map.get(0, 1.0 - class_prob_map.get(1, 0.5)) * 100
                fake_prob = class_prob_map.get(1, 1.0 - class_prob_map.get(0, 0.5)) * 100
                confidence = class_prob_map.get(predicted_class, max(class_prob_map.values()))
            elif hasattr(model, "decision_function"):
                decision_value = float(model.decision_function([text])[0])
                # Sigmoid-like conversion for models without predict_proba
                positive_prob = 1.0 / (1.0 + np.exp(-decision_value))
                fake_prob = positive_prob * 100
                real_prob = 100 - fake_prob
                confidence = max(positive_prob, 1.0 - positive_prob)

            predicted_label = "real" if predicted_class == 0 else "fake"
            verdict = "Likely True / Real News" if predicted_label == "real" else "Likely Fake News"

            return {
                "error": None,
                "model_name": model_name,
                "predicted_label": predicted_label,
                "verdict": verdict,
                "confidence": float(confidence),
                "real_score": float(real_prob),
                "fake_score": float(fake_prob),
            }
        except Exception as e:
            return {
                "error": f"Prediction error: {str(e)}",
                "model_name": model_name,
                "predicted_label": None,
                "verdict": "Uncertain - Needs Verification",
                "confidence": 0.0,
                "real_score": 50.0,
                "fake_score": 50.0,
            }


AdvancedMLManager = MLService
