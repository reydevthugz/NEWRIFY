import flet as ft

from app.views.helpers import modern_button, modern_card


def build_history_view(ctx):
    theme = ctx.get_theme()
    history_container = ft.Container()

    def load_history():
        history_data = ctx.controllers.history.get_history(ctx.state.user_id.current, 20)
        if not history_data:
            history_container.content = ft.Text("No analysis history available", color=theme["text_secondary"])
        else:
            history_items = []
            for item in history_data:
                text_content, pred_score, pred_label, source_url, source_cred, analyzed_at = item
                display_text = text_content[:150] + "..." if len(text_content) > 150 else text_content
                score_color = theme["success"] if pred_score > 70 else theme["warning"] if pred_score > 40 else theme["danger"]
                history_items.append(
                    modern_card(ft.Column([
                        ft.Row([
                            ft.Container(
                                content=ft.Text(f"{pred_score:.1f}%", color="white", weight=ft.FontWeight.BOLD, size=12),
                                bgcolor=score_color,
                                padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                                border_radius=16,
                            ),
                            ft.Text(str(analyzed_at).split()[0], color=theme["text_secondary"], size=12),
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        ft.Container(height=12),
                        ft.Text(display_text, color=theme["text"], size=14),
                        ft.Container(height=8),
                        ft.Text(pred_label, color=score_color, size=12, weight=ft.FontWeight.W_500),
                        ft.Container(height=8, visible=bool(source_url)),
                        ft.Text(f"Source: {source_url}", color=theme["text_secondary"], size=11, visible=bool(source_url)),
                    ], spacing=0), ctx, padding=16)
                )
            history_container.content = ft.Column(history_items, spacing=12)
        ctx.page.update()

    load_history()
    return ft.Column([
        ft.Text("Analysis History", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
        ft.Text("Your recent content credibility analysis results", color=theme["text_secondary"]),
        ft.Container(height=32),
        modern_button("Refresh", lambda e: load_history(), ctx, primary=False, icon=ft.Icons.REFRESH),
        ft.Container(height=24),
        history_container,
    ], spacing=0)
