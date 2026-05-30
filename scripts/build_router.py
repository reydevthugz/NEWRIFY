"""Build app/routes/router.py from extracted main() body."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
body = (ROOT / "app/routes/router_body.tmp").read_text(encoding="utf-8")

# Replace initialization block
old_init = """    # Initialize managers
    db_manager = DatabaseManager()
    test_db_connection(db_manager)
    kaggle_manager = KaggleDatasetManager()
    ml_manager = AdvancedMLManager()
    news_manager = NewsFeedManager(db_manager)
    export_manager = ExportManager(db_manager)"""

new_init = """    container = AppContainer()
    db_manager = container.db_manager
    kaggle_manager = container.kaggle_manager
    ml_manager = container.ml_manager
    news_manager = container.news_manager
    export_manager = container.export_manager
    auth_controller = container.auth_controller
    settings_controller = container.settings_controller"""

body = body.replace(old_init, new_init)

# Remove nested NewsSourceVerifier class (use service import)
start = body.find("    class NewsSourceVerifier:")
if start != -1:
    end = body.find("    def show_auth_page():", start)
    if end != -1:
        body = body[:start] + body[end:]

# Fix news feed auto-analyze predict (dict not tuple)
body = body.replace(
    "score, verdict, confidence = ml_manager.predict(text_to_analyze)",
    "prediction = ml_manager.predict(text_to_analyze)\n                        score = prediction.get('real_score', 50.0)\n                        verdict = prediction.get('verdict', 'Uncertain')\n                        confidence = prediction.get('confidence', 0.0)",
)

header = '''import csv
import hashlib
import io
import json
import os
import re
import threading
import time
from datetime import datetime, timedelta
from urllib.parse import urlparse

import flet as ft
from flet import Icons
import requests

from app.bootstrap import AppContainer
from app.services.source_credibility_service import SourceCredibilityService as NewsSourceVerifier
from app.utils.constants import PrimitiveRef
from app.views.shared.components import (
    build_card_header,
    build_glass_card,
    build_grid_overlay,
    build_shield_logo,
    create_auth_gradient_button,
    create_auth_text_field,
    wrap_auth_screen,
)
from app.views.shared.theme import (
    AUTH_BG_BOTTOM,
    AUTH_BG_TOP,
    AUTH_CARD_BG,
    AUTH_CARD_BORDER,
    AUTH_CYAN,
    AUTH_GLOW_CYAN,
    AUTH_GLOW_PURPLE,
    AUTH_GRADIENT_END,
    AUTH_GRADIENT_START,
    AUTH_HEADER_BG,
    AUTH_INPUT_BG,
    AUTH_INPUT_BORDER,
    AUTH_INPUT_FOCUS,
    AUTH_PLACEHOLDER,
    AUTH_PURPLE,
    AUTH_TEXT,
    AUTH_TEXT_MUTED,
)

'''

(ROOT / "app/routes/router.py").write_text(header + body, encoding="utf-8")
print("router.py built")
