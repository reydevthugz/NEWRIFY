import threading

import flet as ft

from app.views.helpers import modern_button, modern_card


def build_models_view(ctx):
    theme = ctx.get_theme()
    training_progress = ft.ProgressBar(value=0, color=theme["primary"])
    training_text = ft.Text("", color=theme["text"])
    training_container = ft.Container(
        content=ft.Column([training_text, ft.Container(height=8), training_progress], spacing=0),
        visible=False,
    )

    def start_training(e):
        training_container.visible = True
        training_progress.value = 0
        training_text.value = "Initializing training..."
        ctx.page.update()

        def progress_callback(progress, message):
            training_progress.value = progress / 100
            training_text.value = message
            ctx.page.update()

        def train_thread():
            success, message = ctx.controllers.models.train_models(ctx.state.user_id.current, progress_callback)
            if success:
                ctx.show_snackbar("All models trained successfully!", theme["success"])
            else:
                ctx.show_snackbar(message or "Model training failed!", theme["danger"])
            training_container.visible = False
            ctx.page.update()

        threading.Thread(target=train_thread, daemon=True).start()

    performances, best_model = ctx.controllers.models.get_performances()
    model_cards = []
    if performances:
        for model_name, performance in performances.items():
            is_best = model_name == best_model
            model_cards.append(
                modern_card(ft.Column([
                    ft.Row([
                        ft.Text(performance["name"], size=16, weight=ft.FontWeight.BOLD, color=theme["text"]),
                        ft.Container(
                            content=ft.Text("BEST", size=10, color="white", weight=ft.FontWeight.BOLD),
                            bgcolor=theme["success"],
                            padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                            border_radius=12,
                            visible=is_best,
                        ),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Container(height=12),
                    ft.Text(f"Accuracy: {performance['accuracy']:.2%}", color=theme["text"]),
                    ft.Text(f"CV Score: {performance['cv_mean']:.2%} ± {performance['cv_std']:.2%}", color=theme["text_secondary"], size=12),
                ], spacing=0), ctx, padding=16)
            )

    return ft.Column([
        ft.Text("ML Models", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
        ft.Text("Manage and train machine learning models for content verification", color=theme["text_secondary"]),
        ft.Container(height=32),
        modern_card(ft.Column([
            ft.Text("Model Training", size=20, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Container(height=16),
            ft.Text("Train multiple ML models on the latest credibility dataset", color=theme["text_secondary"]),
            ft.Container(height=16),
            modern_button("Start Training", start_training, ctx, icon=ft.Icons.PLAY_ARROW),
            ft.Container(height=16),
            training_container,
        ], spacing=0), ctx, padding=24),
        ft.Container(height=24),
        ft.Text("Model Performance", size=20, weight=ft.FontWeight.BOLD, color=theme["text"]),
        ft.Container(height=16),
        ft.Column(model_cards, spacing=12) if model_cards else ft.Text("No trained models available", color=theme["text_secondary"]),
    ], spacing=0)
