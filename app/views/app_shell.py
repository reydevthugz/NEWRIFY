import flet as ft
from flet import Icons

from app.views.helpers import modern_button, sidebar_item
from app.views.shared.layout import build_app_background, create_app_header
from app.views.user.dashboard_view import build_dashboard_view
from app.views.user.analysis_view import build_analysis_view
from app.views.user.history_view import build_history_view
from app.views.user.export_view import build_export_view
from app.views.user.news_feed_view import build_news_feed_view
from app.views.admin.models_view import build_models_view
from app.views.admin.users_view import build_admin_view
from app.views.admin.settings_view import build_settings_view


def build_view_content(ctx):
    view = ctx.state.current_view.current
    builders = {
        "dashboard": build_dashboard_view,
        "analyze": build_analysis_view,
        "news_feed": build_news_feed_view,
        "history": build_history_view,
        "models": build_models_view,
        "export": build_export_view,
        "admin": build_admin_view,
        "settings": build_settings_view,
    }
    if view in ("admin", "settings") and ctx.state.user_role.current != "admin":
        return build_dashboard_view(ctx)
    builder = builders.get(view, build_dashboard_view)
    return builder(ctx)


def build_main_app(ctx):
    theme = ctx.get_theme()
    if not ctx.controllers.models.is_trained:
        ctx.controllers.models.load_models()

    def logout(e):
        ctx.controllers.auth.logout(ctx.state.user_id.current, ctx.state.username.current)
        ctx.state.user_id.current = None
        ctx.state.username.current = None
        ctx.state.user_role.current = None
        ctx.show_auth_page()

    sidebar_items = [
        ("dashboard", Icons.DASHBOARD, "Dashboard"),
        ("analyze", Icons.FACT_CHECK, "Analyze News"),
        ("news_feed", Icons.FEED, "News Feed"),
        ("history", Icons.HISTORY, "History"),
        ("models", Icons.PSYCHOLOGY, "ML Models"),
        ("export", Icons.DOWNLOAD, "Export Data"),
    ]
    if ctx.state.user_role.current == "admin":
        sidebar_items.extend([
            ("admin", Icons.ADMIN_PANEL_SETTINGS, "Admin Panel"),
            ("settings", Icons.SETTINGS, "System Settings"),
        ])

    sidebar = ft.Container(
        content=ft.Column([
            ft.Container(
                content=ft.Column([
                    ft.CircleAvatar(
                        content=ft.Text(ctx.state.username.current[0].upper(), color="white", weight=ft.FontWeight.BOLD),
                        bgcolor=theme["primary"],
                        radius=30,
                    ),
                    ft.Text(ctx.state.username.current, color=theme["text"], weight=ft.FontWeight.BOLD, size=16),
                    ft.Text(ctx.state.user_role.current.title(), color=theme["text_secondary"], size=12),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8),
                padding=24,
                border=ft.Border.only(bottom=ft.BorderSide(1, theme["border"])),
            ),
            ft.Container(
                content=ft.Column([
                    sidebar_item(icon, text, ctx.navigate_to(view), ctx, active=ctx.state.current_view.current == view)
                    for view, icon, text in sidebar_items
                ], spacing=4),
                padding=16,
                expand=True,
            ),
            ft.Container(
                content=ft.Column([
                    ft.Divider(color=theme["border"]),
                    sidebar_item(
                        Icons.DARK_MODE if ctx.state.theme.current == "light" else Icons.LIGHT_MODE,
                        "Toggle Theme",
                        lambda e: ctx.toggle_theme(),
                        ctx,
                    ),
                    sidebar_item(Icons.LOGOUT, "Logout", logout, ctx),
                ], spacing=4),
                padding=16,
            ),
        ], spacing=0),
        width=280,
        bgcolor=theme["sidebar_bg"],
        border=ft.Border.only(right=ft.BorderSide(1, theme["border"])),
    )

    main_content = build_view_content(ctx)
    return ft.Stack(
        controls=[
            build_app_background(),
            ft.Row([
                sidebar,
                ft.Container(
                    content=ft.Column([
                        create_app_header(theme, ctx.state.current_view.current),
                        ft.Container(
                            content=ft.ListView(
                                controls=[main_content],
                                spacing=10,
                                padding=20,
                                expand=True,
                                auto_scroll=True,
                            ),
                            expand=True,
                        ),
                    ], expand=True),
                    expand=True,
                    bgcolor="transparent",
                    padding=24,
                ),
            ], expand=True, spacing=0),
        ],
        expand=True,
    )
