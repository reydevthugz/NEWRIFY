import threading

import flet as ft

from app.views.helpers import modern_button, modern_card, input_field


def build_analysis_view(ctx):
    theme = ctx.get_theme()
    news_input = input_field("Enter news text to analyze...", ctx, multiline=True)
    url_input = input_field("Enter news source URL (optional)", ctx, prefix_icon=ft.Icons.LINK)
    model_dropdown = ft.Dropdown(
        label="Select ML Model",
        options=[
            ft.dropdown.Option("auto", "Auto (Best Model)"),
            ft.dropdown.Option("logistic_regression", "Logistic Regression"),
            ft.dropdown.Option("random_forest", "Random Forest"),
            ft.dropdown.Option("gradient_boosting", "Gradient Boosting"),
            ft.dropdown.Option("svm", "Support Vector Machine"),
            ft.dropdown.Option("naive_bayes", "Naive Bayes"),
        ],
        value="auto",
        filled=True,
        bgcolor=theme["bg_secondary"],
        border_color=theme["border"],
    )
    result_container = ft.Container(visible=False)

    def show_result(result):
        verdict = result["verdict"]
        combined_score = result["combined_score"]
        text_score_display = result["text_score_display"]
        confidence = result["confidence"]
        source_score = result.get("source_score")
        source_verdict = result.get("source_verdict")
        model_used = result["model_used"]
        explanation = result["explanation"]

        if verdict.startswith("Likely True"):
            result_color = theme["success"]
            icon = ft.Icons.CHECK_CIRCLE
        elif verdict.startswith("Likely Fake"):
            result_color = theme["danger"]
            icon = ft.Icons.WARNING
        else:
            result_color = theme["warning"]
            icon = ft.Icons.INFO

        result_content = ft.Column([
            ft.Row([
                ft.Icon(icon, color=result_color, size=48),
                ft.Column([
                    ft.Text("Analysis Complete", size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Text(verdict, size=18, color=result_color, weight=ft.FontWeight.W_500),
                ], spacing=4),
            ], spacing=20),
            ft.Container(height=24),
            ft.Column([
                ft.Row([
                    ft.Text("Final Confidence Score", size=16, weight=ft.FontWeight.W_500, color=theme["text"]),
                    ft.Text(f"{combined_score:.1f}%", size=20, weight=ft.FontWeight.BOLD, color=result_color),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Container(height=8),
                ft.ProgressBar(value=combined_score / 100, color=result_color, bgcolor=theme["border"], height=12),
                ft.Container(height=16),
                ft.Text(f"Model Confidence: {confidence:.2%}", size=14, color=theme["text_secondary"]),
            ]),
            ft.Container(height=24),
            ft.Column([
                ft.Text("Analysis Breakdown", size=16, weight=ft.FontWeight.W_500, color=theme["text"]),
                ft.Container(height=12),
                ft.Row([
                    ft.Text("Text Analysis:", color=theme["text"]),
                    ft.Text(f"{text_score_display:.1f}%", color=theme["text"], weight=ft.FontWeight.W_500),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Row([
                    ft.Text("Model Used:", color=theme["text"]),
                    ft.Text(model_used or "Auto", color=theme["text"], weight=ft.FontWeight.W_500),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ]),
        ], spacing=0)

        if source_score is not None:
            result_content.controls.append(ft.Row([
                ft.Text("Source Credibility:", color=theme["text"]),
                ft.Text(f"{source_score:.1f}%", color=theme["text"], weight=ft.FontWeight.W_500),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN))
            if source_verdict:
                result_content.controls.append(ft.Text(source_verdict, size=12, color=theme["text_secondary"]))

        result_content.controls.extend([
            ft.Container(height=16),
            ft.Text(f"Reason: {explanation}", size=13, color=theme["text_secondary"]),
            ft.Container(height=24),
            ft.Container(
                content=ft.Text(
                    "💡 This analysis combines multiple ML models with source verification. Always cross-check with reliable sources for important decisions.",
                    size=12, color=theme["text_secondary"], italic=True,
                ),
                padding=16, bgcolor=theme["bg_secondary"], border_radius=8,
            ),
        ])
        result_container.content = modern_card(result_content, ctx, padding=32)
        result_container.visible = True
        ctx.page.update()

    def run_analysis():
        model_name = model_dropdown.value or "auto"
        ok, error, result = ctx.controllers.analysis.analyze(
            ctx.state.user_id.current,
            news_input.value,
            url_input.value,
            model_name,
        )
        if not ok:
            if result and result.get("needs_training"):
                ctx.show_snackbar("Training models... This may take a few minutes.", theme["warning"])

                def train_models():
                    success, _ = ctx.controllers.models.train_models(ctx.state.user_id.current, None)
                    if success:
                        ctx.show_snackbar("Models trained successfully! Analyzing news...", theme["success"])
                        run_analysis()
                    else:
                        ctx.show_snackbar("Model training failed!", theme["danger"])

                threading.Thread(target=train_models, daemon=True).start()
            else:
                ctx.show_snackbar(error or "Analysis failed", theme["danger"])
            return
        if result.get("input_text") and not news_input.value:
            news_input.value = result["input_text"]
        if result.get("url_warning"):
            ctx.show_snackbar(result["url_warning"], theme["warning"])
        show_result(result)

    def analyze_news(e):
        has_text = bool(news_input.value and news_input.value.strip())
        has_url = bool(url_input.value and url_input.value.strip())
        if not has_text and not has_url:
            ctx.show_snackbar("Please enter article text or provide a URL", theme["danger"])
            return
        if not ctx.controllers.models.is_trained:
            ctx.show_snackbar("Training models... This may take a few minutes.", theme["warning"])

            def train_models():
                success, _ = ctx.controllers.models.train_models(ctx.state.user_id.current, None)
                if success:
                    ctx.show_snackbar("Models trained successfully! Analyzing news...", theme["success"])
                    run_analysis()
                else:
                    ctx.show_snackbar("Model training failed!", theme["danger"])

            threading.Thread(target=train_models, daemon=True).start()
            return
        run_analysis()

    return ft.Column([
        ft.Text("Analyze News", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
        ft.Text("Enter news text and optional source URL for comprehensive AI analysis", color=theme["text_secondary"]),
        ft.Container(height=32),
        modern_card(ft.Column([
            news_input,
            ft.Container(height=16),
            ft.Row([
                ft.Container(content=url_input, expand=2),
                ft.Container(content=model_dropdown, expand=1),
            ], spacing=16),
            ft.Container(height=24),
            modern_button("Analyze News", analyze_news, ctx, width=200, icon=ft.Icons.PSYCHOLOGY),
        ], spacing=0), ctx, padding=24),
        ft.Container(height=24),
        result_container,
    ], spacing=0)
