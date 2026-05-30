import csv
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

def main(page: ft.Page):
    page.title = "NEWRIFY"
    page.window_width = 1600
    page.window_height = 1000
    page.window_resizable = True
    page.padding = 0
    page.spacing = 0
    page.bgcolor = AUTH_BG_BOTTOM
    
    container = AppContainer()
    db_manager = container.db_manager
    kaggle_manager = container.kaggle_manager
    ml_manager = container.ml_manager
    news_manager = container.news_manager
    export_manager = container.export_manager
    auth_controller = container.auth_controller
    settings_controller = container.settings_controller
    
    # Initialize ML models in background
    def initialize_models():
        try:
            # Try to load existing models first
            if not ml_manager.load_models():
                # If no models exist, download dataset and train
                success, df = kaggle_manager.download_dataset(None)
                if success:
                    ml_success = ml_manager.train_models(df, None)
                    if not ml_success:
                        print("Warning: Model training failed. Some features may be limited.")
                else:
                    print("Warning: Dataset download failed. Some features may be limited.")
        except Exception as e:
            print(f"Error initializing models: {str(e)}")
            print("Warning: Some features may be limited due to model initialization failure.")
    
    # Start model initialization in background
    model_init_thread = threading.Thread(target=initialize_models, daemon=True)
    model_init_thread.start()
    
    # Add model initialization status tracking
    model_init_status = PrimitiveRef(False)

    def check_model_status():
        if ml_manager.is_trained:
            model_init_status.current = True
            page.update()
        elif not model_init_thread.is_alive():
            # If thread is dead and models aren't trained, something went wrong
            show_snackbar("Warning: Model initialization failed. Some features may be limited.", theme["warning"])
        else:
            # Check again in 1 second
            page.window_destroy = lambda: None  # Prevent window from closing during initialization
            page.window_destroy = lambda: page.window_destroy()
            threading.Timer(1.0, check_model_status).start()
    
    # Start checking model status
    check_model_status()
    
    # Current user state
    current_user_id = PrimitiveRef(None)
    current_username = PrimitiveRef(None)
    current_user_role = PrimitiveRef(None)
    current_theme = PrimitiveRef("light")
    
    # Enhanced color schemes
    themes = {
        "light": {
            "primary": AUTH_CYAN,
            "primary_dark": "#0ea5e9",
            "secondary": "#e2e8f0",
            "accent": AUTH_PURPLE,
            "danger": "#ef4444",
            "warning": "#f59e0b",
            "success": "#22c55e",
            "text": AUTH_TEXT,
            "text_secondary": AUTH_TEXT_MUTED,
            "bg": AUTH_BG_TOP,
            "bg_secondary": AUTH_CARD_BG,
            "card_bg": AUTH_CARD_BG,
            "border": AUTH_CARD_BORDER,
            "gradient": [AUTH_GRADIENT_START, AUTH_GRADIENT_END],
            "sidebar_bg": "rgba(6, 24, 56, 0.92)"
        },
        "dark": {
            "primary": AUTH_CYAN,
            "primary_dark": "#0ea5e9",
            "secondary": "#0f1426",
            "accent": AUTH_PURPLE,
            "danger": "#ef4444",
            "warning": "#f59e0b",
            "success": "#22c55e",
            "text": AUTH_TEXT,
            "text_secondary": AUTH_TEXT_MUTED,
            "bg": AUTH_BG_BOTTOM,
            "bg_secondary": AUTH_CARD_BG,
            "card_bg": AUTH_CARD_BG,
            "border": AUTH_CARD_BORDER,
            "gradient": [AUTH_GRADIENT_START, AUTH_GRADIENT_END],
            "sidebar_bg": "rgba(6, 23, 48, 0.94)"
        }
    }

    def get_theme():
        return themes[current_theme.current]

    def build_app_background():
        return ft.Stack(
            controls=[
                ft.Container(
                    expand=True,
                    gradient=ft.LinearGradient(
                        begin=ft.Alignment.TOP_CENTER,
                        end=ft.Alignment.BOTTOM_CENTER,
                        colors=[AUTH_BG_TOP, AUTH_BG_BOTTOM],
                    ),
                ),
                build_grid_overlay(),
                ft.Container(
                    width=440,
                    height=440,
                    left=-120,
                    top=120,
                    border_radius=220,
                    bgcolor=AUTH_GLOW_CYAN,
                    blur=ft.Blur(100, 100, ft.BlurTileMode.CLAMP),
                ),
                ft.Container(
                    width=380,
                    height=380,
                    right=-80,
                    bottom=80,
                    border_radius=190,
                    bgcolor=AUTH_GLOW_PURPLE,
                    blur=ft.Blur(100, 100, ft.BlurTileMode.CLAMP),
                ),
            ],
            expand=True,
        )

    def create_app_header():
        theme = get_theme()
        return ft.Container(
            content=ft.Row(
                [
                    ft.Row(
                        [
                            ft.Container(
                                width=46,
                                height=46,
                                border_radius=14,
                                gradient=ft.LinearGradient(
                                    begin=ft.Alignment.TOP_LEFT,
                                    end=ft.Alignment.BOTTOM_RIGHT,
                                    colors=[AUTH_GRADIENT_START, AUTH_GRADIENT_END],
                                ),
                                alignment=ft.Alignment.CENTER,
                                content=ft.Icon(Icons.SHIELD, color="white", size=20),
                            ),
                            ft.Column([
                                ft.Row([
                                    ft.Text("NEW", size=18, weight=ft.FontWeight.BOLD, color=AUTH_CYAN),
                                    ft.Text("RIFY", size=18, weight=ft.FontWeight.BOLD, color=AUTH_PURPLE),
                                ], spacing=2),
                                ft.Text("News credibility verification platform", size=12, color=theme["text_secondary"]),
                            ], spacing=2),
                        ], spacing=14,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Text(current_view.current.replace("_", " ").title(), color=theme["text_secondary"], size=13),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            padding=ft.Padding(24, 20, 24, 20),
            bgcolor="transparent",
            border=ft.Border(bottom=ft.BorderSide(1, ft.Colors.with_opacity(0.12, AUTH_TEXT))),
        )
    
    def toggle_theme():
        current_theme.current = "dark" if current_theme.current == "light" else "light"
        page.theme_mode = ft.ThemeMode.DARK if current_theme.current == "dark" else ft.ThemeMode.LIGHT
        
        if current_user_id.current:
            db_manager.update_theme_preference(current_user_id.current, current_theme.current)
            refresh_current_view()
    
    def show_snackbar(message, color=None):
        if color is None:
            color = get_theme()["primary"]
        page.snack_bar = ft.SnackBar(
            content=ft.Text(message, color="white", weight=ft.FontWeight.W_500),
            bgcolor=color,
            duration=4000,
            action="OK",
            close_icon_color="white"
        )
        page.snack_bar.open = True
        page.update()
    
    def create_modern_card(child, padding=24, elevation=2, width=None):
        theme = get_theme()
        return ft.Container(
            content=child,
            padding=padding,
            bgcolor=theme["card_bg"],
            border=ft.Border.all(1, ft.Colors.with_opacity(0.18, AUTH_TEXT)),
            border_radius=18,
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=32,
                color=ft.Colors.with_opacity(0.22, "#000000"),
                offset=ft.Offset(0, 14)
            ) if elevation > 0 else None,
            width=width
        )
    
    def create_input_field(label, password=False, multiline=False, prefix_icon=None):
        theme = get_theme()
        return ft.TextField(
            label=label,
            password=password,
            multiline=multiline,
            min_lines=1 if not multiline else 4,
            max_lines=1 if not multiline else 8,
            border_radius=14,
            filled=True,
            bgcolor=AUTH_INPUT_BG,
            border_color=AUTH_INPUT_BORDER,
            focused_border_color=AUTH_INPUT_FOCUS,
            label_style=ft.TextStyle(color=AUTH_TEXT_MUTED),
            text_style=ft.TextStyle(color=AUTH_TEXT),
            prefix_icon=prefix_icon,
            content_padding=ft.Padding.symmetric(horizontal=18, vertical=14)
        )

    def wrap_event(handler):
        if handler is None:
            return None
        def _wrapped(e):
            try:
                return handler(e)
            except Exception as ex:
                import traceback
                print(f"[ERROR] Event handler {getattr(handler, '__name__', str(handler))} raised: {ex}")
                traceback.print_exc()
        return _wrapped
    
    def create_modern_button(text, on_click, primary=True, width=None, icon=None):
        theme = get_theme()
        button_content = [
            ft.Icon(icon, color="white" if primary else theme["primary"], size=18) if icon else None,
            ft.Text(text, color="white" if primary else theme["text"], size=14, weight=ft.FontWeight.W_600),
        ]
        if icon is None:
            button_content = [button_content[1]]

        if primary:
            return ft.Container(
                content=ft.Row(
                    button_content,
                    spacing=10,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                alignment=ft.Alignment.CENTER,
                width=width,
                height=50,
                padding=ft.Padding.symmetric(horizontal=24),
                border_radius=14,
                gradient=ft.LinearGradient(
                    begin=ft.Alignment.CENTER_LEFT,
                    end=ft.Alignment.CENTER_RIGHT,
                    colors=[AUTH_GRADIENT_START, AUTH_GRADIENT_END],
                ),
                shadow=ft.BoxShadow(
                    spread_radius=0,
                    blur_radius=24,
                    color=ft.Colors.with_opacity(0.28, AUTH_GRADIENT_END),
                    offset=ft.Offset(0, 10),
                ),
                on_click=wrap_event(on_click),
                ink=True,
            )
        return ft.Container(
            content=ft.Row(
                button_content,
                spacing=10,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            alignment=ft.Alignment.CENTER,
            width=width,
            height=50,
            padding=ft.Padding.symmetric(horizontal=24),
            border_radius=14,
            bgcolor=theme["bg_secondary"],
            border=ft.Border.all(1, ft.Colors.with_opacity(0.24, AUTH_CYAN)),
            on_click=wrap_event(on_click),
            ink=True,
        )
    
    def create_sidebar_item(icon, text, on_click, active=False):
        theme = get_theme()
        return ft.Container(
            content=ft.Row([
                ft.Icon(icon, color=AUTH_CYAN if active else AUTH_TEXT_MUTED, size=20),
                ft.Text(text, color=AUTH_TEXT if active else AUTH_TEXT_MUTED, weight=ft.FontWeight.W_500 if active else ft.FontWeight.NORMAL),
            ], spacing=12),
            padding=ft.Padding.symmetric(horizontal=18, vertical=14),
            border_radius=14,
            bgcolor=AUTH_CARD_BG if active else "transparent",
            border=ft.Border(left=ft.BorderSide(4, AUTH_GRADIENT_START if active else "transparent")),
            on_click=wrap_event(on_click),
            ink=True,
        )
    
    # Current view state
    current_view = PrimitiveRef("dashboard")
    
    def refresh_current_view():
        if current_user_id.current:
            show_main_app()
        else:
            show_auth_page()
    
    def navigate_to(view_name):
        def handler(e):
            print(f"[DEBUG] navigate_to -> {view_name}")
            current_view.current = view_name
            show_main_app()
        return handler
    
    # Authentication Page — NEWRIFY dark UI (logic unchanged)
    def create_auth_page():
        theme = get_theme()
        print("[DEBUG] Loading auth (login/signup) page")

        # Signup fields (username_field still maps to DB username)
        username_field = create_auth_text_field(
            "Full Name",
            prefix_icon=Icons.PERSON_OUTLINE,
            hint_text="Your display name",
        )
        email_field = create_auth_text_field(
            "Email Address",
            prefix_icon=Icons.MAIL_OUTLINE,
            hint_text="you@example.com",
        )
        password_field = create_auth_text_field(
            "Password",
            password=True,
            prefix_icon=Icons.LOCK_OUTLINE,
            hint_text="At least 6 characters",
        )
        confirm_password_field = create_auth_text_field(
            "Confirm Password",
            password=True,
            prefix_icon=Icons.LOCK_OUTLINE,
            hint_text="Re-enter your password",
        )

        # Login fields (login_username still authenticates by username in DB)
        login_username = create_auth_text_field(
            "Email Address",
            prefix_icon=Icons.MAIL_OUTLINE,
            hint_text="Username or email",
        )
        login_password = create_auth_text_field(
            "Password",
            password=True,
            prefix_icon=Icons.LOCK_OUTLINE,
        )

        is_login = PrimitiveRef(True)
        auth_card_host = ft.Container()

        def toggle_mode(e):
            is_login.current = not is_login.current
            update_auth_form()

        def handle_forgot_password(e):
            show_snackbar(
                "Password reset is not configured. Contact your administrator.",
                theme["warning"],
            )

        def handle_login(e):
            ok, errors, result = auth_controller.login(login_username.value, login_password.value)
            if errors:
                show_snackbar(list(errors.values())[0], theme["danger"])
                return
            if ok and result:
                current_user_id.current = result[0]
                current_user_role.current = result[1]
                current_username.current = login_username.value
                current_theme.current = result[2] or "light"
                page.theme_mode = ft.ThemeMode.DARK if current_theme.current == "dark" else ft.ThemeMode.LIGHT

                auth_controller.auth_service.log_action(
                    current_user_id.current, "login", f"User {current_username.current} logged in"
                )
                show_snackbar(f"Welcome back, {current_username.current}!", theme["success"])

                page.clean()
                page.add(create_main_app())
                page.update()

        def handle_register(e):
            ok, errors, user_id = auth_controller.register(
                username_field.value,
                email_field.value,
                password_field.value,
                confirm_password_field.value,
            )
            if errors:
                show_snackbar(list(errors.values())[0], theme["danger"])
                return
            if ok and user_id:
                current_user_id.current = user_id
                current_user_role.current = "user"
                current_username.current = username_field.value
                current_theme.current = "light"

                auth_controller.auth_service.log_action(
                    current_user_id.current, "register", f"New user registered: {current_username.current}"
                )
                show_snackbar(f"Welcome, {current_username.current}!", theme["success"])

                current_view.current = "dashboard"
                page.clean()
                page.add(create_main_app())
                page.update()

        def update_auth_form():
            if is_login.current:
                password_label_row = ft.Row(
                    [
                        ft.Text("Password", size=13, color=AUTH_TEXT_MUTED),
                        ft.Container(expand=True),
                        ft.TextButton(
                            "Forgot password?",
                            on_click=handle_forgot_password,
                            style=ft.ButtonStyle(
                                color=AUTH_CYAN,
                                padding=ft.Padding(0, 0, 0, 0),
                            ),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                )
                login_password.label = None
                form_fields = ft.Column(
                    [
                        build_card_header(
                            "Welcome back",
                            "Enter your details to access your account",
                        ),
                        login_username,
                        ft.Container(height=16),
                        password_label_row,
                        login_password,
                        ft.Container(height=24),
                        create_auth_gradient_button("Sign In →", handle_login),
                        ft.Container(height=20),
                        ft.Row(
                            [
                                ft.Text("Don't have an account? ", color=AUTH_TEXT_MUTED, size=13),
                                ft.TextButton(
                                    "Sign Up",
                                    on_click=toggle_mode,
                                    style=ft.ButtonStyle(color=AUTH_PURPLE),
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.CENTER,
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                    spacing=0,
                )
            else:
                form_fields = ft.Column(
                    [
                        build_card_header(
                            "Create an account",
                            "Join NEWRIFY to start verifying content",
                        ),
                        username_field,
                        ft.Container(height=14),
                        email_field,
                        ft.Container(height=14),
                        password_field,
                        ft.Container(height=14),
                        confirm_password_field,
                        ft.Container(height=24),
                        create_auth_gradient_button("Create Account →", handle_register),
                        ft.Container(height=20),
                        ft.Row(
                            [
                                ft.Text("Already have an account? ", color=AUTH_TEXT_MUTED, size=13),
                                ft.TextButton(
                                    "Log In",
                                    on_click=toggle_mode,
                                    style=ft.ButtonStyle(color=AUTH_CYAN),
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.CENTER,
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                    spacing=0,
                )

            auth_card_host.content = build_glass_card(form_fields)
            page.update()

        update_auth_form()
        return wrap_auth_screen(auth_card_host)
    
    def create_main_app():
        theme = get_theme()
     
        if not ml_manager.is_trained:
            ml_manager.load_models()
        
        def logout(e):
            db_manager.log_action(current_user_id.current, "logout", f"User {current_username.current} logged out")
            current_user_id.current = None
            current_username.current = None
            current_user_role.current = None
            show_auth_page()
    
        sidebar_items = [
            ("dashboard", Icons.DASHBOARD, "Dashboard"),
            ("analyze", Icons.FACT_CHECK, "Analyze News"),
            ("news_feed", Icons.FEED, "News Feed"),
            ("history", Icons.HISTORY, "History"),
            ("models", Icons.PSYCHOLOGY, "ML Models"),
            ("export", Icons.DOWNLOAD, "Export Data")
        ]
        
        if current_user_role.current == "admin":
            sidebar_items.extend([
                ("admin", Icons.ADMIN_PANEL_SETTINGS, "Admin Panel"),
                ("settings", Icons.SETTINGS, "System Settings")
            ])
        
        sidebar = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Column([
                        ft.CircleAvatar(
                            content=ft.Text(current_username.current[0].upper(), color="white", weight=ft.FontWeight.BOLD),
                            bgcolor=theme["primary"],
                            radius=30
                        ),
                        ft.Text(current_username.current, color=theme["text"], weight=ft.FontWeight.BOLD, size=16),
                        ft.Text(current_user_role.current.title(), color=theme["text_secondary"], size=12)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8),
                    padding=24,
                    border=ft.Border.only(bottom=ft.BorderSide(1, theme["border"]))
                ),
              
                ft.Container(
                    content=ft.Column([
                        create_sidebar_item(icon, text, navigate_to(view), current_view.current == view)
                        for view, icon, text in sidebar_items
                    ], spacing=4),
                    padding=16,
                    expand=True
                ),

                ft.Container(
                    content=ft.Column([
                        ft.Divider(color=theme["border"]),
                        create_sidebar_item(
                            Icons.DARK_MODE if current_theme.current == "light" else Icons.LIGHT_MODE,
                            "Toggle Theme",
                            lambda e: toggle_theme()
                        ),
                        create_sidebar_item(Icons.LOGOUT, "Logout", logout)
                    ], spacing=4),
                    padding=16
                )
            ], spacing=0),
            width=280,
            bgcolor=theme["sidebar_bg"],
            border=ft.Border.only(right=ft.BorderSide(1, theme["border"]))
        )
        
        main_content = create_view_content()
        
        return ft.Stack(
            controls=[
                build_app_background(),
                ft.Row([
                    sidebar,
                    ft.Container(
                        content=ft.Column([
                            create_app_header(),
                            ft.Container(
                                content=ft.ListView(
                                    controls=[main_content],
                                    spacing=10,
                                    padding=20,
                                    expand=True,
                                    auto_scroll=True,
                                ),
                                expand=True,
                            )
                        ], expand=True),
                        expand=True,
                        bgcolor="transparent",
                        padding=24,
                    )
                ], expand=True, spacing=0),
            ],
            expand=True,
        )
    
    def create_view_content():
        view = current_view.current
        print(f"[DEBUG] create_view_content -> view={view}")
        
        if view == "dashboard":
            return create_dashboard_view()
        elif view == "analyze":
            return create_analyze_view()
        elif view == "news_feed":
            return create_news_feed_view()
        elif view == "history":
            return create_history_view()
        elif view == "models":
            return create_models_view()
        elif view == "export":
            return create_export_view()
        elif view == "admin" and current_user_role.current == "admin":
            return create_admin_view()
        elif view == "settings" and current_user_role.current == "admin":
            return create_settings_view()
        else:
            return create_dashboard_view()
    
    def create_dashboard_view():
        theme = get_theme()
        print("[DEBUG] Loading dashboard view")
        
        stats = db_manager.get_system_stats()
     
        history = db_manager.get_user_history(current_user_id.current, limit=100)
        
        if history:
            scores = [record[1] for record in history]
            avg_score = sum(scores) / len(scores)
            fake_count = sum(1 for record in history if "fake" in record[2].lower())
            real_count = sum(1 for record in history if "real" in record[2].lower())
            uncertain_count = len(history) - fake_count - real_count
            
            recent_scores = [record[1] for record in history if (datetime.now() - datetime.strptime(record[5], '%Y-%m-%d %H:%M:%S')).days <= 7]
            recent_avg = sum(recent_scores) / len(recent_scores) if recent_scores else 0
            
            source_scores = [record[4] for record in history if record[4] is not None]
            source_avg = sum(source_scores) / len(source_scores) if source_scores else 0
        else:
            avg_score = 0
            fake_count = 0
            real_count = 0
            uncertain_count = 0
            recent_avg = 0
            source_avg = 0
        
        stats_cards = ft.Row([
            create_modern_card(
                ft.Column([
                    ft.Row([
                        ft.Icon(ft.Icons.PEOPLE, color=theme["primary"], size=32),
                        ft.Column([
                            ft.Text(str(stats['active_users']), size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                            ft.Text("Active Users", color=theme["text_secondary"])
                        ], spacing=0)
                    ], spacing=16)
                ], spacing=8),
                padding=24
            ),
            create_modern_card(
                ft.Column([
                    ft.Row([
                        ft.Icon(ft.Icons.ANALYTICS, color=theme["accent"], size=32),
                        ft.Column([
                            ft.Text(str(stats['total_analyses']), size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                            ft.Text("Total Analyses", color=theme["text_secondary"])
                        ], spacing=0)
                    ], spacing=16)
                ], spacing=8),
                padding=24
            ),
            create_modern_card(
                ft.Column([
                    ft.Row([
                        ft.Icon(ft.Icons.TRENDING_UP, color=theme["warning"], size=32),
                        ft.Column([
                            ft.Text(str(stats['recent_analyses']), size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                            ft.Text("Last 24 Hours", color=theme["text_secondary"])
                        ], spacing=0)
                    ], spacing=16)
                ], spacing=8),
                padding=24
            ),
            create_modern_card(
                ft.Column([
                    ft.Row([
                        ft.Icon(ft.Icons.SCORE, color=theme["success"], size=32),
                        ft.Column([
                            ft.Text(f"{avg_score:.1f}%", size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                            ft.Text("Avg. Credibility", color=theme["text_secondary"])
                        ], spacing=0)
                    ], spacing=16)
                ], spacing=8),
                padding=24
            )
        ], spacing=24)
        
        total_analyzed = fake_count + real_count + uncertain_count
        visualization_cards = ft.Row([
            create_modern_card(
                ft.Column([
                    ft.Text("Credibility Distribution", size=18, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Container(height=16),
                    ft.Row([
                        ft.Column([
                            ft.Text(f"{fake_count}", size=32, weight=ft.FontWeight.BOLD, color=theme["danger"]),
                            ft.Text("Fake News", color=theme["text_secondary"]),
                            ft.Text(f"({(fake_count/total_analyzed*100):.1f}%)" if total_analyzed > 0 else "(0.0%)", color=theme["text_secondary"], size=12)
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                        ft.Column([
                            ft.Text(f"{real_count}", size=32, weight=ft.FontWeight.BOLD, color=theme["success"]),
                            ft.Text("Real News", color=theme["text_secondary"]),
                            ft.Text(f"({(real_count/total_analyzed*100):.1f}%)" if total_analyzed > 0 else "(0.0%)", color=theme["text_secondary"], size=12)
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                        ft.Column([
                            ft.Text(f"{uncertain_count}", size=32, weight=ft.FontWeight.BOLD, color=theme["warning"]),
                            ft.Text("Uncertain", color=theme["text_secondary"]),
                            ft.Text(f"({(uncertain_count/total_analyzed*100):.1f}%)" if total_analyzed > 0 else "(0.0%)", color=theme["text_secondary"], size=12)
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
                    ], alignment=ft.MainAxisAlignment.SPACE_EVENLY),
                    ft.Container(height=16),
                    ft.Text(f"Total Analyzed: {total_analyzed}", size=14, color=theme["text"], weight=ft.FontWeight.W_500),
                    ft.Container(height=8),
                    ft.Row([
                        ft.Container(
                            content=ft.Text("Fake", size=10, color="white"),
                            bgcolor=theme["danger"],
                            padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                            border_radius=4
                        ),
                        ft.Container(
                            content=ft.Text("Real", size=10, color="white"),
                            bgcolor=theme["success"],
                            padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                            border_radius=4
                        ),
                        ft.Container(
                            content=ft.Text("Uncertain", size=10, color="white"),
                            bgcolor=theme["warning"],
                            padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                            border_radius=4
                        )
                    ], alignment=ft.MainAxisAlignment.CENTER, spacing=8)
                ], spacing=0),
                padding=24,
                width=400
            ),
         
            create_modern_card(
                ft.Column([
                    ft.Text("Source Credibility", size=18, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Container(height=16),
                    ft.Row([
                        ft.Icon(ft.Icons.VERIFIED, color=theme["success"], size=32),
                        ft.Column([
                            ft.Text(f"{source_avg:.1f}%", size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                            ft.Text("Average Source Score", color=theme["text_secondary"])
                        ], spacing=0)
                    ], spacing=16),
                    ft.Container(height=16),
                    ft.Text(
                        "Based on verified news sources and domain reputation",
                        size=12,
                        color=theme["text_secondary"],
                        italic=True
                    )
                ], spacing=0),
                padding=24,
                width=300
            ),
        
            create_modern_card(
                ft.Column([
                    ft.Text("Recent Performance", size=18, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Container(height=16),
                    ft.Row([
                        ft.Icon(ft.Icons.TRENDING_UP, color=theme["warning"], size=32),
                        ft.Column([
                            ft.Text(f"{recent_avg:.1f}%", size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                            ft.Text("7-Day Average", color=theme["text_secondary"])
                        ], spacing=0)
                    ], spacing=16),
                    ft.Container(height=16),
                    ft.Text(
                        "Average credibility score over the last 7 days",
                        size=12,
                        color=theme["text_secondary"],
                        italic=True
                    )
                ], spacing=0),
                padding=24,
                width=300
            )
        ], spacing=24)
        
        quick_actions = create_modern_card(
            ft.Column([
                ft.Text("Quick Actions", size=20, weight=ft.FontWeight.BOLD, color=theme["text"]),
                ft.Container(height=16),
                ft.Row([
                    create_modern_button(
                        "Analyze News", 
                        lambda e: navigate_to("analyze"), 
                        icon=ft.Icons.FACT_CHECK,
                        primary=model_init_status.current
                    ),
                    create_modern_button(
                        "View History", 
                        lambda e: navigate_to("history"), 
                        primary=False, 
                        icon=ft.Icons.HISTORY
                    ),
                    create_modern_button(
                        "Export Data", 
                        lambda e: navigate_to("export"), 
                        primary=False, 
                        icon=ft.Icons.DOWNLOAD
                    )
                ], spacing=16),
                ft.Container(height=8),
                ft.Text(
                    "💡 ML models are initializing..." if not model_init_status.current else "✅ All systems ready",
                    size=12,
                    color=theme["warning"] if not model_init_status.current else theme["success"],
                    italic=True
                )
            ]),
            padding=24
        )
        
        return ft.Column([
            ft.Text("Dashboard", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Text("Welcome to your NEWRIFY dashboard", color=theme["text_secondary"]),
            ft.Container(height=32),
            stats_cards,
            ft.Container(height=24),
            visualization_cards,
            ft.Container(height=24),
            quick_actions
        ], spacing=0)
    
    def create_analyze_view():
        theme = get_theme()
        print("[DEBUG] Loading analyze view")
        
        news_input = create_input_field("Enter news text to analyze...", multiline=True)
        url_input = create_input_field("Enter news source URL (optional)", prefix_icon=ft.Icons.LINK)
        model_dropdown = ft.Dropdown(
            label="Select ML Model",
            options=[
                ft.dropdown.Option("auto", "Auto (Best Model)"),
                ft.dropdown.Option("logistic_regression", "Logistic Regression"),
                ft.dropdown.Option("random_forest", "Random Forest"),
                ft.dropdown.Option("gradient_boosting", "Gradient Boosting"),
                ft.dropdown.Option("svm", "Support Vector Machine"),
                ft.dropdown.Option("naive_bayes", "Naive Bayes")
            ],
            value="auto",
            filled=True,
            bgcolor=theme["bg_secondary"],
            border_color=theme["border"]
        )
        
        result_container = ft.Container(visible=False)

        def extract_article_text_from_url(url):
            """Fetch readable article text from URL for URL-only analysis."""
            try:
                response = requests.get(
                    url,
                    timeout=12,
                    headers={
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
                    },
                )
                response.raise_for_status()
                html_content = response.text

                try:
                    from bs4 import BeautifulSoup  # Optional dependency
                    soup = BeautifulSoup(html_content, "html.parser")
                    for tag in soup(["script", "style", "noscript"]):
                        tag.decompose()

                    article = soup.find("article")
                    if article:
                        raw_text = article.get_text(" ", strip=True)
                    else:
                        paragraph_texts = [
                            p.get_text(" ", strip=True)
                            for p in soup.find_all("p")
                            if p.get_text(" ", strip=True)
                        ]
                        raw_text = " ".join(paragraph_texts)
                except Exception:
                    stripped_html = re.sub(r"<script.*?>.*?</script>", " ", html_content, flags=re.I | re.S)
                    stripped_html = re.sub(r"<style.*?>.*?</style>", " ", stripped_html, flags=re.I | re.S)
                    raw_text = re.sub(r"<[^>]+>", " ", stripped_html)

                clean_text = re.sub(r"\s+", " ", raw_text).strip()
                if len(clean_text) < 120:
                    return None, (
                        "Unable to extract article text from this URL. "
                        "Please paste the full article text."
                    )

                return clean_text, None
            except Exception:
                return None, (
                    "Unable to extract article text from this URL. "
                    "Please paste the full article text."
                )

        def is_listing_or_category_url(url):
            lowered = url.lower()
            listing_patterns = ["/category/", "/categories/", "/tag/", "/tags/", "/search", "/latest", "/news/"]
            if any(pattern in lowered for pattern in listing_patterns):
                return True
            try:
                parsed = urlparse(url)
                path_parts = [part for part in parsed.path.split("/") if part]
                return len(path_parts) <= 1
            except Exception:
                return False
        
        def analyze_news(e):
            has_text_input = bool(news_input.value and news_input.value.strip())
            has_url_input = bool(url_input.value and url_input.value.strip())

            if not has_text_input and not has_url_input:
                show_snackbar("Please enter article text or provide a URL", theme["danger"])
                return
            
            if not ml_manager.is_trained:
                show_snackbar("Training models... This may take a few minutes.", theme["warning"])
                
                def train_models():
                    success, df = kaggle_manager.download_dataset(None)
                    if success:
                        ml_success = ml_manager.train_models(df, None)
                        if ml_success:
                            show_snackbar("Models trained successfully! Analyzing news...", theme["success"])
                            analyze_text()
                        else:
                            show_snackbar("Model training failed!", theme["danger"])
                    else:
                        show_snackbar("Dataset preparation failed!", theme["danger"])
                
                threading.Thread(target=train_models, daemon=True).start()
                return
            
            analyze_text()
        
        def analyze_text():
            selected_model = model_dropdown.value if model_dropdown.value != "auto" else None
            
            try:
                input_text = (news_input.value or "").strip()
                input_url = (url_input.value or "").strip()

                if not input_text and input_url:
                    extracted_text, extraction_error = extract_article_text_from_url(input_url)
                    if extraction_error:
                        show_snackbar(extraction_error, theme["warning"])
                        return
                    input_text = extracted_text
                    news_input.value = input_text

                    if is_listing_or_category_url(input_url):
                        show_snackbar(
                            "This looks like a listing/category page. A direct article URL is recommended.",
                            theme["warning"],
                        )

                if not input_text:
                    show_snackbar("Please enter a complete news article text", theme["danger"])
                    return

                if len(input_text) < 80:
                    verdict = "Insufficient Text - Please enter a complete news article."
                    combined_score = 50.0
                    text_score_display = 50.0
                    confidence = 0.0
                    source_score = None
                    source_verdict = None
                    model_used = selected_model or ml_manager.best_model or "Auto"
                    explanation = "The submitted text is too short for reliable linguistic analysis."
                else:
                    prediction = ml_manager.predict(input_text, selected_model)
                    if prediction.get("error"):
                        show_snackbar(prediction["error"], theme["danger"])
                        return

                    text_real_score = prediction["real_score"]
                    text_score_display = text_real_score
                    confidence = prediction["confidence"]
                    model_used = prediction["model_name"] or (selected_model or ml_manager.best_model)
                    source_score = None
                    source_verdict = None

                    if input_url:
                        source_verifier = NewsSourceVerifier(db_manager)
                        source_score, source_verdict = source_verifier.verify_source(input_url)

                    source_is_known = (
                        source_score is not None
                        and source_verdict is not None
                        and "Unknown source" not in source_verdict
                    )
                    if source_is_known:
                        combined_score = (text_real_score * 0.80) + (source_score * 0.20)
                    else:
                        combined_score = text_real_score

                    if confidence < 0.52:
                        verdict = "Uncertain - Needs Verification"
                    elif combined_score >= 50:
                        verdict = "Likely True / Real News"
                    else:
                        verdict = "Likely Fake News"

                    if confidence >= 0.65:
                        confidence_note = "High confidence"
                    elif confidence >= 0.55:
                        confidence_note = "Moderate confidence - please verify with reliable sources"
                    else:
                        confidence_note = "Low confidence - verification is strongly recommended"

                    source_reason = (
                        "Source credibility was unknown/neutral, so the decision was based mainly on text analysis."
                        if source_score is None or not source_is_known
                        else f"Source credibility ({source_score:.1f}%) was used as a supporting factor."
                    )
                    explanation = (
                        f"The model predicted {'real' if text_real_score >= 50 else 'fake'} patterns in the article text. "
                        f"{source_reason} {confidence_note}."
                    )

                if verdict.startswith("Likely True"):
                    result_color = theme["success"]
                    icon = ft.Icons.CHECK_CIRCLE
                elif verdict.startswith("Likely Fake"):
                    result_color = theme["danger"]
                    icon = ft.Icons.WARNING
                else:
                    result_color = theme["warning"]
                    icon = ft.Icons.INFO

                stored_input = input_text if input_text else (news_input.value or "")
                stored_url = input_url if input_url else None

                db_manager.save_analysis(
                    current_user_id.current,
                    stored_input,
                    combined_score,
                    verdict,
                    stored_url,
                    source_score
                )
              
                result_content = ft.Column([
                    ft.Row([
                        ft.Icon(icon, color=result_color, size=48),
                        ft.Column([
                            ft.Text("Analysis Complete", size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                            ft.Text(verdict, size=18, color=result_color, weight=ft.FontWeight.W_500)
                        ], spacing=4)
                    ], spacing=20),
                    
                    ft.Container(height=24),
                    
                    ft.Column([
                        ft.Row([
                            ft.Text("Final Confidence Score", size=16, weight=ft.FontWeight.W_500, color=theme["text"]),
                            ft.Text(f"{combined_score:.1f}%", size=20, weight=ft.FontWeight.BOLD, color=result_color)
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        ft.Container(height=8),
                        ft.ProgressBar(
                            value=combined_score/100, 
                            color=result_color, 
                            bgcolor=theme["border"], 
                            height=12
                        ),
                        ft.Container(height=16),
                        ft.Text(f"Model Confidence: {confidence:.2%}", size=14, color=theme["text_secondary"])
                    ]),
                    
                    ft.Container(height=24),
                    
                    ft.Column([
                        ft.Text("Analysis Breakdown", size=16, weight=ft.FontWeight.W_500, color=theme["text"]),
                        ft.Container(height=12),
                        ft.Row([
                            ft.Text("Text Analysis:", color=theme["text"]),
                            ft.Text(f"{text_score_display:.1f}%", color=theme["text"], weight=ft.FontWeight.W_500)
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        ft.Row([
                            ft.Text("Model Used:", color=theme["text"]),
                            ft.Text(model_used or "Auto", color=theme["text"], weight=ft.FontWeight.W_500)
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                    ])
                ], spacing=0)
                
                if source_score is not None:
                    result_content.controls.append(
                        ft.Row([
                            ft.Text("Source Credibility:", color=theme["text"]),
                            ft.Text(f"{source_score:.1f}%", color=theme["text"], weight=ft.FontWeight.W_500)
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                    )
                    if source_verdict:
                        result_content.controls.append(
                            ft.Text(source_verdict, size=12, color=theme["text_secondary"])
                        )

                result_content.controls.append(ft.Container(height=16))
                result_content.controls.append(
                    ft.Text(f"Reason: {explanation}", size=13, color=theme["text_secondary"])
                )
                
                result_content.controls.append(ft.Container(height=24))
                result_content.controls.append(
                    ft.Container(
                        content=ft.Text(
                            "💡 This analysis combines multiple ML models with source verification. Always cross-check with reliable sources for important decisions.",
                            size=12,
                            color=theme["text_secondary"],
                            italic=True
                        ),
                        padding=16,
                        bgcolor=theme["bg_secondary"],
                        border_radius=8
                    )
                )
                
                result_container.content = create_modern_card(result_content, padding=32)
                result_container.visible = True
                page.update()
                
            except Exception as e:
                show_snackbar(f"Analysis failed: {str(e)}", theme["danger"])
        
        return ft.Column([
            ft.Text("Analyze News", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Text("Enter news text and optional source URL for comprehensive AI analysis", color=theme["text_secondary"]),
            ft.Container(height=32),
            
            create_modern_card(
                ft.Column([
                    news_input,
                    ft.Container(height=16),
                    ft.Row([
                        ft.Container(content=url_input, expand=2),
                        ft.Container(content=model_dropdown, expand=1)
                    ], spacing=16),
                    ft.Container(height=24),
                    create_modern_button("Analyze News", analyze_news, width=200, icon=ft.Icons.PSYCHOLOGY)
                ], spacing=0),
                padding=24
            ),
            
            ft.Container(height=24),
            result_container
        ], spacing=0)
    
    def create_models_view():
        theme = get_theme()
        print("[DEBUG] Loading models view")
        
        training_progress = ft.ProgressBar(value=0, color=theme["primary"])
        training_text = ft.Text("", color=theme["text"])
        training_container = ft.Container(
            content=ft.Column([
                training_text,
                ft.Container(height=8),
                training_progress
            ], spacing=0),
            visible=False
        )
        
        def start_training(e):
            training_container.visible = True
            training_progress.value = 0
            training_text.value = "Initializing training..."
            page.update()
            
            def progress_callback(progress, message):
                training_progress.value = progress / 100
                training_text.value = message
                page.update()
            
            def train_thread():
                success, df = kaggle_manager.download_dataset(progress_callback)
                if success:
                    ml_success = ml_manager.train_models(df, progress_callback)
                    if ml_success:
                        show_snackbar("All models trained successfully!", theme["success"])
                        db_manager.log_action(current_user_id.current, "model_training", "Successfully trained ML models")
                    else:
                        show_snackbar("Model training failed!", theme["danger"])
                else:
                    show_snackbar("Dataset preparation failed!", theme["danger"])
                
                training_container.visible = False
                page.update()
            
            threading.Thread(target=train_thread, daemon=True).start()
     
        model_cards = []
        if ml_manager.model_performances:
            for model_name, performance in ml_manager.model_performances.items():
                is_best = model_name == ml_manager.best_model
                card_color = theme["success"] if is_best else theme["card_bg"]
                
                model_cards.append(
                    create_modern_card(
                        ft.Column([
                            ft.Row([
                                ft.Text(performance['name'], size=16, weight=ft.FontWeight.BOLD, color=theme["text"]),
                                ft.Container(
                                    content=ft.Text("BEST", size=10, color="white", weight=ft.FontWeight.BOLD),
                                    bgcolor=theme["success"],
                                    padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                    border_radius=12,
                                    visible=is_best
                                )
                            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                            ft.Container(height=12),
                            ft.Text(f"Accuracy: {performance['accuracy']:.2%}", color=theme["text"]),
                            ft.Text(f"CV Score: {performance['cv_mean']:.2%} ± {performance['cv_std']:.2%}", color=theme["text_secondary"], size=12)
                        ], spacing=0),
                        padding=16
                    )
                )
        
        return ft.Column([
            ft.Text("ML Models", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Text("Manage and train machine learning models for content verification", color=theme["text_secondary"]),
            ft.Container(height=32),
        
            create_modern_card(
                ft.Column([
                    ft.Text("Model Training", size=20, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Container(height=16),
                    ft.Text("Train multiple ML models on the latest credibility dataset", color=theme["text_secondary"]),
                    ft.Container(height=16),
                    create_modern_button("Start Training", start_training, icon=ft.Icons.PLAY_ARROW),
                    ft.Container(height=16),
                    training_container
                ], spacing=0),
                padding=24
            ),
            
            ft.Container(height=24),
       
            ft.Text("Model Performance", size=20, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Container(height=16),
            ft.Column(model_cards, spacing=12) if model_cards else ft.Text("No trained models available", color=theme["text_secondary"])
        ], spacing=0)
    
    def create_export_view():
        theme = get_theme()
        print("[DEBUG] Loading export view")
   
        progress_dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Exporting..."),
            content=ft.Column([
                ft.ProgressBar(width=400),
                ft.Text("Preparing export...", size=14, color=theme["text_secondary"])
            ], tight=True, spacing=10),
            actions_alignment=ft.MainAxisAlignment.END
        )
        
        def show_progress(message):
            progress_dialog.content.controls[1].value = message
            page.dialog = progress_dialog
            page.update()
        
        def hide_progress():
            page.dialog = None
            page.update()
        
        def export_pdf(e):
            try:
                show_progress("Creating export directory...")
                
                export_dir = os.path.join(os.path.expanduser("~"), "Documents", "NEWRIFY", "exports")
                os.makedirs(export_dir, exist_ok=True)
           
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = os.path.join(export_dir, f"analysis_history_{current_user_id.current}_{timestamp}.pdf")
                
                show_progress("Generating PDF report...")
                success, result = export_manager.export_analysis_history_pdf(current_user_id.current, filename)
                
                hide_progress()
                
                if success:
                    show_snackbar(f"PDF exported successfully to: {filename}", theme["success"])
                    db_manager.log_action(current_user_id.current, "export", f"Exported analysis history to PDF: {filename}")
               
                    try:
                        os.startfile(export_dir)
                    except Exception as e:
                        show_snackbar(f"File exported but could not open folder: {str(e)}", theme["warning"])
                        show_snackbar(f"File location: {filename}", theme["info"])
                else:
                    show_snackbar(f"Export failed: {result}", theme["danger"])
            except Exception as e:
                hide_progress()
                show_snackbar(f"Export error: {str(e)}", theme["danger"])
        
        def export_csv(e):
            try:
                show_progress("Creating export directory...")

                export_dir = os.path.join(os.path.expanduser("~"), "Documents", "NEWRIFY", "exports")
                os.makedirs(export_dir, exist_ok=True)
           
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = os.path.join(export_dir, f"analysis_history_{current_user_id.current}_{timestamp}.csv")
                
                show_progress("Generating CSV file...")
                success, result = export_manager.export_analysis_history_csv(current_user_id.current, filename)
                
                hide_progress()
                
                if success:
                    show_snackbar(f"CSV exported successfully to: {filename}", theme["success"])
                    db_manager.log_action(current_user_id.current, "export", f"Exported analysis history to CSV: {filename}")
               
                    try:
                        os.startfile(export_dir)
                    except Exception as e:
                        show_snackbar(f"File exported but could not open folder: {str(e)}", theme["warning"])
                        show_snackbar(f"File location: {filename}", theme["info"])
                else:
                    show_snackbar(f"Export failed: {result}", theme["danger"])
            except Exception as e:
                hide_progress()
                show_snackbar(f"Export error: {str(e)}", theme["danger"])
 
        export_options = ft.Column([
            ft.Text("Export Options", size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Text("Choose your preferred export format", color=theme["text_secondary"]),
            ft.Container(height=32),
            
            ft.Row([
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.PICTURE_AS_PDF, size=48, color=theme["primary"]),
                        ft.Container(height=16),
                        ft.Text("PDF Report", size=20, weight=ft.FontWeight.BOLD, color=theme["text"]),
                        ft.Text("Comprehensive analysis report with:", color=theme["text_secondary"]),
                        ft.Container(height=8),
                        ft.Column([
                            ft.Row([ft.Icon(ft.Icons.CHECK, size=16, color=theme["success"]), 
                                  ft.Text("Visual charts and graphs", color=theme["text"])]),
                            ft.Row([ft.Icon(ft.Icons.CHECK, size=16, color=theme["success"]), 
                                  ft.Text("Summary statistics", color=theme["text"])]),
                            ft.Row([ft.Icon(ft.Icons.CHECK, size=16, color=theme["success"]), 
                                  ft.Text("Detailed analysis history", color=theme["text"])])
                        ], spacing=8),
                        ft.Container(height=16),
                        create_modern_button("Export PDF", export_pdf, icon=ft.Icons.DOWNLOAD)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=24,
                    bgcolor=theme["bg_secondary"],
                    border_radius=12,
                    width=300
                ),
                
                ft.Container(width=32),
                
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.TABLE_CHART, size=48, color=theme["accent"]),
                        ft.Container(height=16),
                        ft.Text("CSV Data", size=20, weight=ft.FontWeight.BOLD, color=theme["text"]),
                        ft.Text("Raw data export with:", color=theme["text_secondary"]),
                        ft.Container(height=8),
                        ft.Column([
                            ft.Row([ft.Icon(ft.Icons.CHECK, size=16, color=theme["success"]), 
                                  ft.Text("Complete analysis data", color=theme["text"])]),
                            ft.Row([ft.Icon(ft.Icons.CHECK, size=16, color=theme["success"]), 
                                  ft.Text("Metadata and statistics", color=theme["text"])]),
                            ft.Row([ft.Icon(ft.Icons.CHECK, size=16, color=theme["success"]), 
                                  ft.Text("Spreadsheet compatible", color=theme["text"])])
                        ], spacing=8),
                        ft.Container(height=16),
                        create_modern_button("Export CSV", export_csv, icon=ft.Icons.DOWNLOAD)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=24,
                    bgcolor=theme["bg_secondary"],
                    border_radius=12,
                    width=300
                )
            ], alignment=ft.MainAxisAlignment.CENTER)
        ], spacing=0)
        
        return export_options
    
    def create_news_feed_view():
        theme = get_theme()
        print("[DEBUG] Loading news feed view")
        
        news_container = ft.Container()
        
        def auto_analyze_news(e):
            def analyze_thread():
                try:
                    conn = db_manager.get_connection()
                    cursor = conn.cursor()
                    cursor.execute("""
                        SELECT id, title, description, url, source
                        FROM news_feeds
                        WHERE analysis_status = 'pending'
                        ORDER BY published_at DESC
                    """)
                    articles = cursor.fetchall()
                    
                    if not articles:
                        show_snackbar("No new articles to analyze", theme["info"])
                        return
                    
                    show_snackbar(f"Analyzing {len(articles)} articles...", theme["info"])
                    
                    for i, article in enumerate(articles):
                        article_id, title, description, url, source = article
                        
                        text_to_analyze = f"{title}\n{description}" if description else title
                       
                        prediction = ml_manager.predict(text_to_analyze)
                        score = prediction.get('real_score', 50.0)
                        verdict = prediction.get('verdict', 'Uncertain')
                        confidence = prediction.get('confidence', 0.0)
                      
                        source_score = None
                        if url:
                            source_verifier = NewsSourceVerifier(db_manager)
                            source_score, _ = source_verifier.verify_source(url)
                     
                        if source_score:
                            combined_score = (score * 0.7) + (source_score * 0.3)
                        else:
                            combined_score = score
                  
                        cursor.execute("""
                            UPDATE news_feeds
                            SET credibility_score = %s, analysis_status = 'analyzed'
                            WHERE id = %s
                        """, (combined_score, article_id))

                        db_manager.save_analysis(
                            current_user_id.current,
                            text_to_analyze,
                            combined_score,
                            verdict,
                            url,
                            source_score
                        )
                        
                        progress = (i + 1) * 100 // len(articles)
                        show_snackbar(f"Analyzing articles... {progress}%", theme["info"])
                    
                    conn.commit()
                    conn.close()
                    
                    show_snackbar("Analysis complete!", theme["success"])
                    load_news_feed()
                    
                except Exception as e:
                    show_snackbar(f"Analysis failed: {str(e)}", theme["danger"])
            
            threading.Thread(target=analyze_thread, daemon=True).start()
        
        def fetch_news(e):
            def progress_callback(progress, message):
                pass
            
            def fetch_thread():
                success, count = news_manager.fetch_latest_news(progress_callback)
                if success:
                    show_snackbar(f"Fetched {count} news articles", theme["success"])
                    load_news_feed()
                    auto_analyze_news(None)
                else:
                    show_snackbar("Failed to fetch news", theme["danger"])
            
            threading.Thread(target=fetch_thread, daemon=True).start()
        
        def load_news_feed():
            news_data = news_manager.get_recent_news(20)
            
            if not news_data:
                news_container.content = ft.Text("No news articles available", color=theme["text_secondary"])
            else:
                news_items = []
                for article in news_data:
                    title, description, url, source, published_at, credibility_score, analysis_status = article
                    
                    if credibility_score:
                        if credibility_score > 70:
                            cred_color = theme["success"]
                        elif credibility_score > 40:
                            cred_color = theme["warning"]
                        else:
                            cred_color = theme["danger"]
                    else:
                        cred_color = theme["text_secondary"]
                    
                    news_items.append(
                        create_modern_card(
                            ft.Column([
                                ft.Row([
                                    ft.Text(title, size=16, weight=ft.FontWeight.BOLD, color=theme["text"]),
                                    ft.Container(
                                        content=ft.Text(
                                            f"{credibility_score:.0f}%" if credibility_score else "Pending",
                                            color="white",
                                            size=12,
                                            weight=ft.FontWeight.BOLD
                                        ),
                                        bgcolor=cred_color,
                                        padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                        border_radius=12
                                    )
                                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                                ft.Container(height=8),
                                ft.Text(description or "No description available", color=theme["text_secondary"], size=14),
                                ft.Container(height=8),
                                ft.Row([
                                    ft.Text(source, color=theme["primary"], size=12, weight=ft.FontWeight.W_500),
                                    ft.Text(str(published_at).split()[0] if published_at else "Unknown", color=theme["text_secondary"], size=12)
                                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                            ], spacing=0),
                            padding=16
                        )
                    )
                
                news_container.content = ft.Column(news_items, spacing=12)
            
            page.update()
        
        load_news_feed()
        
        return ft.Column([
            ft.Text("News Feed", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Text("Real-time news analysis and verification", color=theme["text_secondary"]),
            ft.Container(height=32),
            
            ft.Row([
                create_modern_button("Refresh Feed", fetch_news, icon=ft.Icons.REFRESH),
                create_modern_button("Auto-Analyze", auto_analyze_news, primary=False, icon=ft.Icons.AUTO_MODE)
            ], spacing=16),
            
            ft.Container(height=24),
            news_container
        ], spacing=0)
    
    def create_history_view():
        theme = get_theme()
        print("[DEBUG] Loading history view")
        
        history_container = ft.Container()
        
        def load_history():
            history_data = db_manager.get_user_history(current_user_id.current, 20)
            
            if not history_data:
                history_container.content = ft.Text("No analysis history available", color=theme["text_secondary"])
            else:
                history_items = []
                for item in history_data:
                    text_content, pred_score, pred_label, source_url, source_cred, analyzed_at = item
                    
                    display_text = text_content[:150] + "..." if len(text_content) > 150 else text_content
                    
                    score_color = theme["success"] if pred_score > 70 else theme["warning"] if pred_score > 40 else theme["danger"]
                    
                    history_items.append(
                        create_modern_card(
                            ft.Column([
                                ft.Row([
                                    ft.Container(
                                        content=ft.Text(f"{pred_score:.1f}%", color="white", weight=ft.FontWeight.BOLD, size=12),
                                        bgcolor=score_color,
                                        padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                                        border_radius=16
                                    ),
                                    ft.Text(analyzed_at.split()[0], color=theme["text_secondary"], size=12)
                                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                                ft.Container(height=12),
                                ft.Text(display_text, color=theme["text"], size=14),
                                ft.Container(height=8),
                                ft.Text(pred_label, color=score_color, size=12, weight=ft.FontWeight.W_500),
                                ft.Container(height=8, visible=bool(source_url)),
                                ft.Text(f"Source: {source_url}", color=theme["text_secondary"], size=11, visible=bool(source_url))
                            ], spacing=0),
                            padding=16
                        )
                    )
                
                history_container.content = ft.Column(history_items, spacing=12)
            
            page.update()
        
        load_history()
        
        return ft.Column([
            ft.Text("Analysis History", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Text("Your recent content credibility analysis results", color=theme["text_secondary"]),
            ft.Container(height=32),
            
            create_modern_button("Refresh", lambda e: load_history(), primary=False, icon=ft.Icons.REFRESH),
            ft.Container(height=24),
            history_container
        ], spacing=0)
    
    def create_admin_view():
        theme = get_theme()
        print("[DEBUG] Loading admin view")
        
        users_container = ft.Container()
        
        def load_users():
            users_data = db_manager.get_all_users()
            
            if not users_data:
                users_container.content = ft.Text("No users found", color=theme["text_secondary"])
            else:
                user_items = []
                for user in users_data:
                    user_id, username, email, role, created_at, last_login, is_active = user
                    
                    status_color = theme["success"] if is_active else theme["danger"]
                    status_text = "Active" if is_active else "Inactive"
                    
                    def toggle_user_status(user_id, current_status):
                        def handler(e):
                            new_status = not current_status
                            db_manager.update_user_status(user_id, new_status)
                            show_snackbar(f"User status updated", theme["success"])
                            load_users()
                        return handler
                    
                    user_items.append(
                        create_modern_card(
                            ft.Row([
                                ft.Column([
                                    ft.Text(username, size=16, weight=ft.FontWeight.BOLD, color=theme["text"]),
                                    ft.Text(email, color=theme["text_secondary"], size=12),
                                    ft.Text(f"Role: {role.title()}", color=theme["text"], size=12)
                                ], spacing=4),
                                ft.Column([
                                    ft.Container(
                                        content=ft.Text(status_text, color="white", size=10, weight=ft.FontWeight.BOLD),
                                        bgcolor=status_color,
                                        padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                        border_radius=12
                                    ),
                                    ft.TextButton(
                                        "Toggle Status",
                                        on_click=toggle_user_status(user_id, is_active),
                                        style=ft.ButtonStyle(color=theme["primary"])
                                    )
                                ], horizontal_alignment=ft.CrossAxisAlignment.END, spacing=8)
                            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                            padding=16
                        )
                    )
                
                users_container.content = ft.Column(user_items, spacing=12)
            
            page.update()

        load_users()
        
        return ft.Column([
            ft.Text("Admin Panel", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Text("Manage users and system settings", color=theme["text_secondary"]),
            ft.Container(height=32),
            
            create_modern_button("Refresh Users", lambda e: load_users(), primary=False, icon=ft.Icons.REFRESH),
            ft.Container(height=24),
            users_container
        ], spacing=0)
    
    def create_settings_view():
        theme = get_theme()
        print("[DEBUG] Loading settings view")
        
        kaggle_username = create_input_field("Kaggle Username", prefix_icon=ft.Icons.PERSON)
        kaggle_key = create_input_field("Kaggle API Key", password=True, prefix_icon=ft.Icons.KEY)
        news_api_key = create_input_field("News API Key", password=True, prefix_icon=ft.Icons.API)
        
        def save_kaggle_settings(e):
            if kaggle_username.value and kaggle_key.value:
                success, message = kaggle_manager.setup_kaggle_credentials(kaggle_username.value, kaggle_key.value)
                if success:
                    show_snackbar(message, theme["success"])
                    db_manager.log_action(current_user_id.current, "settings", "Updated Kaggle API credentials")
                else:
                    show_snackbar(message, theme["danger"])
            else:
                show_snackbar("Please fill in both fields", theme["warning"])
        
        def save_news_settings(e):
            if news_api_key.value:
                success, message = news_manager.setup_news_api(news_api_key.value)
                if success:
                    show_snackbar(message, theme["success"])
                    db_manager.log_action(current_user_id.current, "settings", "Updated News API credentials")
                else:
                    show_snackbar(message, theme["danger"])
            else:
                show_snackbar("Please enter API key", theme["warning"])
        
        return ft.Column([
            ft.Text("System Settings", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Text("Configure API keys and system parameters", color=theme["text_secondary"]),
            ft.Container(height=32),
            
            create_modern_card(
                ft.Column([
                    ft.Text("Kaggle API Configuration", size=18, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Container(height=16),
                    kaggle_username,
                    ft.Container(height=12),
                    kaggle_key,
                    ft.Container(height=16),
                    create_modern_button("Save Kaggle Settings", save_kaggle_settings, icon=ft.Icons.SAVE)
                ], spacing=0),
                padding=24
            ),
            
            ft.Container(height=24),
            
            create_modern_card(
                ft.Column([
                    ft.Text("News API Configuration", size=18, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Container(height=16),
                    news_api_key,
                    ft.Container(height=16),
                    create_modern_button("Save News Settings", save_news_settings, icon=ft.Icons.SAVE)
                ], spacing=0),
                padding=24
            )
        ], spacing=0)

    def show_auth_page():
        page.clean()
        page.add(create_auth_page())
        page.update()
    
    def show_main_app():
        page.clean()
        page.add(create_main_app())
        page.update()
    
    show_auth_page()

    # Interactive in-app harness: build each view, find clickable controls and simulate clicks
    try:
        print("[SMOKE] Starting interactive harness")
        view_builders = [
            create_dashboard_view,
            create_analyze_view,
            create_news_feed_view,
            create_history_view,
            create_models_view,
            create_export_view,
            create_admin_view,
            create_settings_view,
            create_auth_page,
        ]

        target_labels = {
            "Export PDF",
            "Export CSV",
            "Refresh Feed",
            "Auto-Analyze",
            "Analyze News",
            "Start Training",
            "Refresh",
            "Refresh Users",
            "Save Kaggle Settings",
            "Save News Settings",
            "Login",
            "Sign Up",
        }

        def gather_controls(ctrl):
            seen = set()
            stack = [ctrl]
            while stack:
                c = stack.pop()
                if c is None:
                    continue
                cid = id(c)
                if cid in seen:
                    continue
                seen.add(cid)
                yield c
                # children: .content, .controls
                try:
                    if hasattr(c, 'controls') and getattr(c, 'controls'):
                        for cc in list(getattr(c, 'controls')):
                            stack.append(cc)
                except Exception:
                    pass
                try:
                    cont = getattr(c, 'content', None)
                    if cont is not None:
                        # if content is list-like
                        if isinstance(cont, (list, tuple)):
                            for cc in cont:
                                stack.append(cc)
                        else:
                            stack.append(cont)
                except Exception:
                    pass

        def extract_text_from_control(c):
            try:
                # ft.Text may expose .value or .text
                if hasattr(c, 'value') and isinstance(getattr(c, 'value'), str):
                    return c.value
                if hasattr(c, 'text') and isinstance(getattr(c, 'text'), str):
                    return c.text
                # fallback for label-like attr
                if hasattr(c, '__repr__'):
                    return None
            except Exception:
                return None
            return None

        for vb in view_builders:
            print(f"[SMOKE] Building {vb.__name__}")
            try:
                view = vb()
                print(f"[SMOKE] Built {vb.__name__}")

                # find clickable controls with matching labels
                clicks_found = 0
                for c in gather_controls(view):
                    handler = getattr(c, 'on_click', None)
                    if callable(handler):
                        # try to find a text label inside this control
                        label = None
                        for inner in gather_controls(c):
                            if inner is c:
                                continue
                            txt = extract_text_from_control(inner)
                            if txt:
                                label = txt.strip()
                                break
                        if label and label in target_labels:
                            clicks_found += 1
                            print(f"[SMOKE] Simulating click on '{label}' in {vb.__name__}")
                            try:
                                handler(None)
                                print(f"[SMOKE] Click OK: {label}")
                            except Exception as e:
                                import traceback
                                print(f"[SMOKE] Click ERROR {label}: {e}")
                                traceback.print_exc()
                print(f"[SMOKE] {vb.__name__}: simulated {clicks_found} clicks")

            except Exception as e:
                import traceback
                print(f"[SMOKE] ERROR building {vb.__name__}: {e}")
                traceback.print_exc()
    except Exception as e:
        print(f"[SMOKE] Unexpected error in interactive harness: {e}")