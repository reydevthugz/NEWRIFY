from dataclasses import dataclass, field
from typing import Any, Callable, Optional

from app.utils.constants import PrimitiveRef


@dataclass
class AppState:
    user_id: PrimitiveRef = field(default_factory=lambda: PrimitiveRef(None))
    username: PrimitiveRef = field(default_factory=lambda: PrimitiveRef(None))
    user_role: PrimitiveRef = field(default_factory=lambda: PrimitiveRef(None))
    theme: PrimitiveRef = field(default_factory=lambda: PrimitiveRef("light"))
    current_view: PrimitiveRef = field(default_factory=lambda: PrimitiveRef("dashboard"))
    model_init_status: PrimitiveRef = field(default_factory=lambda: PrimitiveRef(False))


@dataclass
class ViewContext:
    page: Any
    controllers: Any
    state: AppState
    themes: dict
    get_theme: Callable[[], dict]
    show_snackbar: Callable[[str, Optional[str]], None]
    navigate_to: Callable[[str], Callable]
    refresh_current_view: Callable[[], None]
    toggle_theme: Callable[[], None]
    show_main_app: Callable[[], None]
    show_auth_page: Callable[[], None]
