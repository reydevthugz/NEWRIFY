from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ml = (ROOT / "app/services/_extract_ml.txt").read_text(encoding="utf-8")
ml = ml.replace("class AdvancedMLManager:", "class MLService:")
ml = ml.replace('self.model_dir = "models"', "self.model_dir = str(MODEL_DIR)")
ml_header = '''import json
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

'''
(ROOT / "app/services/ml_service.py").write_text(
    ml_header + ml + "\n\nAdvancedMLManager = MLService\n", encoding="utf-8"
)

kg = (ROOT / "app/services/_extract_kaggle.txt").read_text(encoding="utf-8")
kg = kg.replace("class KaggleDatasetManager:", "class KaggleDatasetService:")
kg = kg.replace('self.dataset_path = "fake_news_dataset.csv"', "self.dataset_path = str(DATASET_PATH)")
kg = kg.replace('fake_file = "Fake.csv"', "fake_file = str(FAKE_CSV)")
kg = kg.replace('true_file = "True.csv"', "true_file = str(TRUE_CSV)")
kg_header = '''import contextlib
import importlib
import io
import json
import os

import pandas as pd

from app.config.settings import DATASET_PATH, FAKE_CSV, KAGGLE_AVAILABLE, TRUE_CSV

'''
(ROOT / "app/services/kaggle_dataset_service.py").write_text(
    kg_header + kg + "\n\nKaggleDatasetManager = KaggleDatasetService\n", encoding="utf-8"
)

news = (ROOT / "app/services/_extract_news.txt").read_text(encoding="utf-8")
news = news.replace("class NewsFeedManager:", "class NewsFeedService:")
news = news.replace(
    "def __init__(self, db_manager):\n        self.db_manager = db_manager",
    "def __init__(self, db_manager=None):\n        self.db_manager = db_manager",
)
news_header = '''from datetime import datetime, timedelta

from mysql.connector import IntegrityError as MySQLIntegrityError

from app.config.database import get_connection
from app.config.settings import NEWSAPI_AVAILABLE

if NEWSAPI_AVAILABLE:
    from newsapi import NewsApiClient

'''
news = news.replace("self.db_manager.get_connection()", "get_connection()")
(ROOT / "app/services/news_feed_service.py").write_text(
    news_header + news + "\n\nNewsFeedManager = NewsFeedService\n", encoding="utf-8"
)

exp = (ROOT / "app/services/_extract_export.txt").read_text(encoding="utf-8")
exp = exp.replace("class ExportManager:", "class ExportService:")
exp = exp.replace(
    "def __init__(self, db_manager):\n        self.db_manager = db_manager",
    "def __init__(self, db_manager=None):\n        self.db_manager = db_manager",
)
exp_header = '''import csv
import io
import json
import os
from datetime import datetime

from mysql.connector import Error as MySQLError
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.config.database import get_connection
from app.config.settings import EXPORTS_DIR

'''
exp = exp.replace("self.db_manager.get_connection()", "get_connection()")
exp = exp.replace("self.db_manager.exports_dir", "str(EXPORTS_DIR)")
(ROOT / "app/services/export_service.py").write_text(
    exp_header + exp + "\n\nExportManager = ExportService\n", encoding="utf-8"
)

print("Services built.")
