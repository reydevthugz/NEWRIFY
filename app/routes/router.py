import os
import threading

import flet as ft

from app.bootstrap import AppContainer
from app.context import AppState, ViewContext
from app.utils.constants import PrimitiveRef
from app.views.app_shell import build_main_app
from app.views.auth.auth_view import build_auth_view
from app.views.shared.theme import AUTH_BG_BOTTOM
from app.views.shared.theme_palette import build_themes


def main(page: ft.Page):
    page.title = "NEWRIFY"
    page.window_width = 1600
    page.window_height = 1000
    page.window_resizable = True
    page.padding = 0
    page.spacing = 0
    page.bgcolor = AUTH_BG_BOTTOM

    container = AppContainer()
    state = AppState()
    themes = build_themes()

    def get_theme():
        return themes[state.theme.current]

    def show_snackbar(message, color=None):
        if color is None:
            color = get_theme()["primary"]
        page.snack_bar = ft.SnackBar(
            content=ft.Text(message, color="white", weight=ft.FontWeight.W_500),
            bgcolor=color,
            duration=4000,
            action="OK",
            close_icon_color="white",
        )
        page.snack_bar.open = True
        page.update()

    def refresh_current_view():
        show_main_app()

    def navigate_to(view_name):
        def handler(e):
            state.current_view.current = view_name
            refresh_current_view()
        return handler

    def toggle_theme():
        state.theme.current = "dark" if state.theme.current == "light" else "light"
        page.theme_mode = ft.ThemeMode.DARK if state.theme.current == "dark" else ft.ThemeMode.LIGHT
        if state.user_id.current:
            container.controllers.auth.update_theme(state.user_id.current, state.theme.current)
            refresh_current_view()

    ctx = ViewContext(
        page=page,
        controllers=container.controllers,
        state=state,
        themes=themes,
        get_theme=get_theme,
        show_snackbar=show_snackbar,
        navigate_to=navigate_to,
        refresh_current_view=refresh_current_view,
        toggle_theme=toggle_theme,
        show_main_app=lambda: None,
        show_auth_page=lambda: None,
    )

    def show_auth_page():
        page.clean()
        page.add(build_auth_view(ctx))
        page.update()

    def show_main_app():
        page.clean()
        page.add(build_main_app(ctx))
        page.update()

    ctx.show_main_app = show_main_app
    ctx.show_auth_page = show_auth_page

    def initialize_models():
        try:
            if not container.controllers.models.load_models():
                success, df = container.kaggle_service.download_dataset(None)
                if success:
                    container.controllers.models.train_models(None, None)
        except Exception as e:
            print(f"Error initializing models: {e}")

    model_init_thread = threading.Thread(target=initialize_models, daemon=True)
    model_init_thread.start()

    def check_model_status():
        if container.controllers.models.is_trained:
            state.model_init_status.current = True
            page.update()
        elif not model_init_thread.is_alive():
            show_snackbar("Warning: Model initialization failed. Some features may be limited.", get_theme()["warning"])
        else:
            threading.Timer(1.0, check_model_status).start()

    check_model_status()
    show_auth_page()

    if os.getenv("NEWRIFY_SMOKE_TEST"):
        _run_smoke_test(ctx)


def _run_smoke_test(ctx):
    from app.views.user.dashboard_view import build_dashboard_view
    from app.views.user.analysis_view import build_analysis_view
    from app.views.user.news_feed_view import build_news_feed_view
    from app.views.user.history_view import build_history_view
    from app.views.admin.models_view import build_models_view
    from app.views.user.export_view import build_export_view
    from app.views.admin.users_view import build_admin_view
    from app.views.admin.settings_view import build_settings_view

    builders = [
        build_dashboard_view, build_analysis_view, build_news_feed_view,
        build_history_view, build_models_view, build_export_view,
        build_admin_view, build_settings_view, build_auth_view,
    ]
    for builder in builders:
        try:
            ctrl = builder(ctx)
            print(f"[SMOKE] Built {builder.__name__}: {type(ctrl).__name__}")
        except Exception as ex:
            print(f"[SMOKE] Failed {builder.__name__}: {ex}")
