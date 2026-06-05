import threading

import flet as ft

from app.views.helpers import modern_button, modern_card


def build_news_feed_view(ctx):
    theme = ctx.get_theme()
    news_container = ft.Container()

    def load_news_feed():
        news_data = ctx.controllers.news_feed.list_recent(20)
        if not news_data:
            news_container.content = ft.Text("No news articles available", color=theme["text_secondary"])
        else:
            news_items = []
            for article in news_data:
                title, description, url, source, published_at, credibility_score, analysis_status = article
                if credibility_score:
                    cred_color = theme["success"] if credibility_score > 70 else theme["warning"] if credibility_score > 40 else theme["danger"]
                else:
                    cred_color = theme["text_secondary"]
                news_items.append(
                    modern_card(ft.Column([
                        ft.Row([
                            ft.Text(title, size=16, weight=ft.FontWeight.BOLD, color=theme["text"]),
                            ft.Container(
                                content=ft.Text(
                                    f"{credibility_score:.0f}%" if credibility_score else "Pending",
                                    color="white", size=12, weight=ft.FontWeight.BOLD,
                                ),
                                bgcolor=cred_color,
                                padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                border_radius=12,
                            ),
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        ft.Container(height=8),
                        ft.Text(description or "No description available", color=theme["text_secondary"], size=14),
                        ft.Container(height=8),
                        ft.Row([
                            ft.Text(source, color=theme["primary"], size=12, weight=ft.FontWeight.W_500),
                            ft.Text(str(published_at).split()[0] if published_at else "Unknown", color=theme["text_secondary"], size=12),
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ], spacing=0), ctx, padding=16)
                )
            news_container.content = ft.Column(news_items, spacing=12)
        ctx.page.update()

    def auto_analyze_news(e):
        def analyze_thread():
            try:
                count = ctx.controllers.news_feed.auto_analyze(ctx.state.user_id.current)
                if count == 0:
                    ctx.show_snackbar("No new articles to analyze", theme["info"])
                else:
                    ctx.show_snackbar(f"Analyzed {count} articles!", theme["success"])
                    load_news_feed()
            except Exception as ex:
                ctx.show_snackbar(f"Analysis failed: {str(ex)}", theme["danger"])

        threading.Thread(target=analyze_thread, daemon=True).start()

    def fetch_news(e):
        def fetch_thread():
            success, count = ctx.controllers.news_feed.fetch(None)
            if success:
                ctx.show_snackbar(f"Fetched {count} news articles", theme["success"])
                load_news_feed()
                auto_analyze_news(None)
            else:
                ctx.show_snackbar("Failed to fetch news", theme["danger"])

        threading.Thread(target=fetch_thread, daemon=True).start()

    load_news_feed()
    return ft.Column([
        ft.Text("News Feed", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
        ft.Text("Real-time news analysis and verification", color=theme["text_secondary"]),
        ft.Container(height=32),
        ft.Row([
            modern_button("Refresh Feed", fetch_news, ctx, icon=ft.Icons.REFRESH),
            modern_button("Auto-Analyze", auto_analyze_news, ctx, primary=False, icon=ft.Icons.AUTO_MODE),
        ], spacing=16),
        ft.Container(height=24),
        news_container,
    ], spacing=0)
