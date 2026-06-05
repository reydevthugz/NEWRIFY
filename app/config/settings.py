import importlib.util
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")

EXPORTS_DIR = BASE_DIR / "exports"
# Trained ML artifacts (.pkl) — not Python domain models in app/models/
MODEL_DIR = BASE_DIR / "models"
DATASET_PATH = BASE_DIR / "fake_news_dataset.csv"
FAKE_CSV = BASE_DIR / "Fake.csv"
TRUE_CSV = BASE_DIR / "True.csv"

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "NEWRIFY")

NEWSAPI_AVAILABLE = False
try:
    from newsapi import NewsApiClient  # noqa: F401
    NEWSAPI_AVAILABLE = True
except ImportError:
    try:
        import newsapi as newsapi_pkg
        if hasattr(newsapi_pkg, "NewsApiClient"):
            NEWSAPI_AVAILABLE = True
    except Exception:
        NEWSAPI_AVAILABLE = False

KAGGLE_AVAILABLE = importlib.util.find_spec("kaggle") is not None

REQUIRED_TABLES = (
    "users",
    "analysis_history",
    "news_sources",
    "news_feeds",
    "system_logs",
)
