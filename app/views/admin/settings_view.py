import flet as ft

from app.views.helpers import modern_button, modern_card, input_field


def build_settings_view(ctx):
    theme = ctx.get_theme()
    kaggle_username = input_field("Kaggle Username", ctx, prefix_icon=ft.Icons.PERSON)
    kaggle_key = input_field("Kaggle API Key", ctx, password=True, prefix_icon=ft.Icons.KEY)
    news_api_key = input_field("News API Key", ctx, password=True, prefix_icon=ft.Icons.API)

    def save_kaggle_settings(e):
        if kaggle_username.value and kaggle_key.value:
            success, message = ctx.controllers.settings.save_kaggle(
                ctx.state.user_id.current, kaggle_username.value, kaggle_key.value
            )
            ctx.show_snackbar(message, theme["success"] if success else theme["danger"])
        else:
            ctx.show_snackbar("Please fill in both fields", theme["warning"])

    def save_news_settings(e):
        if news_api_key.value:
            success, message = ctx.controllers.settings.save_news(ctx.state.user_id.current, news_api_key.value)
            ctx.show_snackbar(message, theme["success"] if success else theme["danger"])
        else:
            ctx.show_snackbar("Please enter API key", theme["warning"])

    return ft.Column([
        ft.Text("System Settings", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
        ft.Text("Configure API keys and system parameters", color=theme["text_secondary"]),
        ft.Container(height=32),
        modern_card(ft.Column([
            ft.Text("Kaggle API Configuration", size=18, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Container(height=16),
            kaggle_username,
            ft.Container(height=12),
            kaggle_key,
            ft.Container(height=16),
            modern_button("Save Kaggle Settings", save_kaggle_settings, ctx, icon=ft.Icons.SAVE),
        ], spacing=0), ctx, padding=24),
        ft.Container(height=24),
        modern_card(ft.Column([
            ft.Text("News API Configuration", size=18, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Container(height=16),
            news_api_key,
            ft.Container(height=16),
            modern_button("Save News Settings", save_news_settings, ctx, icon=ft.Icons.SAVE),
        ], spacing=0), ctx, padding=24),
    ], spacing=0)
