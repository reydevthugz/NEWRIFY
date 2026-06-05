from app.views.shared.theme import (
    AUTH_BG_BOTTOM,
    AUTH_BG_TOP,
    AUTH_CARD_BG,
    AUTH_CARD_BORDER,
    AUTH_CYAN,
    AUTH_GRADIENT_END,
    AUTH_GRADIENT_START,
    AUTH_PURPLE,
    AUTH_TEXT,
    AUTH_TEXT_MUTED,
)


def build_themes():
    base = {
        "primary": AUTH_CYAN,
        "primary_dark": "#0ea5e9",
        "accent": AUTH_PURPLE,
        "danger": "#ef4444",
        "warning": "#f59e0b",
        "success": "#22c55e",
        "text": AUTH_TEXT,
        "text_secondary": AUTH_TEXT_MUTED,
        "card_bg": AUTH_CARD_BG,
        "border": AUTH_CARD_BORDER,
        "gradient": [AUTH_GRADIENT_START, AUTH_GRADIENT_END],
    }
    return {
        "light": {
            **base,
            "secondary": "#e2e8f0",
            "bg": AUTH_BG_TOP,
            "bg_secondary": AUTH_CARD_BG,
            "sidebar_bg": "rgba(6, 24, 56, 0.92)",
        },
        "dark": {
            **base,
            "secondary": "#0f1426",
            "bg": AUTH_BG_BOTTOM,
            "bg_secondary": AUTH_CARD_BG,
            "sidebar_bg": "rgba(6, 23, 48, 0.94)",
        },
    }
