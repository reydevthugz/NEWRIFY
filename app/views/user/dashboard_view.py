import flet as ft

from app.views.helpers import modern_button, modern_card


def build_dashboard_view(ctx):
    theme = ctx.get_theme()
    data = ctx.controllers.user.get_dashboard_data(ctx.state.user_id.current)
    stats = data["stats"]
    avg_score = data["avg_score"]
    fake_count = data["fake_count"]
    real_count = data["real_count"]
    uncertain_count = data["uncertain_count"]
    recent_avg = data["recent_avg"]
    source_avg = data["source_avg"]
    total_analyzed = fake_count + real_count + uncertain_count

    stats_cards = ft.Row([
        modern_card(ft.Column([
            ft.Row([
                ft.Icon(ft.Icons.PEOPLE, color=theme["primary"], size=32),
                ft.Column([
                    ft.Text(str(stats["active_users"]), size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Text("Active Users", color=theme["text_secondary"]),
                ], spacing=0),
            ], spacing=16),
        ], spacing=8), ctx, padding=24),
        modern_card(ft.Column([
            ft.Row([
                ft.Icon(ft.Icons.ANALYTICS, color=theme["accent"], size=32),
                ft.Column([
                    ft.Text(str(stats["total_analyses"]), size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Text("Total Analyses", color=theme["text_secondary"]),
                ], spacing=0),
            ], spacing=16),
        ], spacing=8), ctx, padding=24),
        modern_card(ft.Column([
            ft.Row([
                ft.Icon(ft.Icons.TRENDING_UP, color=theme["warning"], size=32),
                ft.Column([
                    ft.Text(str(stats["recent_analyses"]), size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Text("Last 24 Hours", color=theme["text_secondary"]),
                ], spacing=0),
            ], spacing=16),
        ], spacing=8), ctx, padding=24),
        modern_card(ft.Column([
            ft.Row([
                ft.Icon(ft.Icons.SCORE, color=theme["success"], size=32),
                ft.Column([
                    ft.Text(f"{avg_score:.1f}%", size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Text("Avg. Credibility", color=theme["text_secondary"]),
                ], spacing=0),
            ], spacing=16),
        ], spacing=8), ctx, padding=24),
    ], spacing=24)

    visualization_cards = ft.Row([
        modern_card(ft.Column([
            ft.Text("Credibility Distribution", size=18, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Container(height=16),
            ft.Row([
                ft.Column([
                    ft.Text(f"{fake_count}", size=32, weight=ft.FontWeight.BOLD, color=theme["danger"]),
                    ft.Text("Fake News", color=theme["text_secondary"]),
                    ft.Text(f"({(fake_count/total_analyzed*100):.1f}%)" if total_analyzed > 0 else "(0.0%)", color=theme["text_secondary"], size=12),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Column([
                    ft.Text(f"{real_count}", size=32, weight=ft.FontWeight.BOLD, color=theme["success"]),
                    ft.Text("Real News", color=theme["text_secondary"]),
                    ft.Text(f"({(real_count/total_analyzed*100):.1f}%)" if total_analyzed > 0 else "(0.0%)", color=theme["text_secondary"], size=12),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Column([
                    ft.Text(f"{uncertain_count}", size=32, weight=ft.FontWeight.BOLD, color=theme["warning"]),
                    ft.Text("Uncertain", color=theme["text_secondary"]),
                    ft.Text(f"({(uncertain_count/total_analyzed*100):.1f}%)" if total_analyzed > 0 else "(0.0%)", color=theme["text_secondary"], size=12),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            ], alignment=ft.MainAxisAlignment.SPACE_EVENLY),
            ft.Container(height=16),
            ft.Text(f"Total Analyzed: {total_analyzed}", size=14, color=theme["text"], weight=ft.FontWeight.W_500),
        ], spacing=0), ctx, padding=24, width=400),
        modern_card(ft.Column([
            ft.Text("Source Credibility", size=18, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Container(height=16),
            ft.Row([
                ft.Icon(ft.Icons.VERIFIED, color=theme["success"], size=32),
                ft.Column([
                    ft.Text(f"{source_avg:.1f}%", size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Text("Average Source Score", color=theme["text_secondary"]),
                ], spacing=0),
            ], spacing=16),
        ], spacing=0), ctx, padding=24, width=300),
        modern_card(ft.Column([
            ft.Text("Recent Performance", size=18, weight=ft.FontWeight.BOLD, color=theme["text"]),
            ft.Container(height=16),
            ft.Row([
                ft.Icon(ft.Icons.TRENDING_UP, color=theme["warning"], size=32),
                ft.Column([
                    ft.Text(f"{recent_avg:.1f}%", size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Text("7-Day Average", color=theme["text_secondary"]),
                ], spacing=0),
            ], spacing=16),
        ], spacing=0), ctx, padding=24, width=300),
    ], spacing=24)

    quick_actions = modern_card(ft.Column([
        ft.Text("Quick Actions", size=20, weight=ft.FontWeight.BOLD, color=theme["text"]),
        ft.Container(height=16),
        ft.Row([
            modern_button("Analyze News", ctx.navigate_to("analyze"), ctx, icon=ft.Icons.FACT_CHECK, primary=ctx.state.model_init_status.current),
            modern_button("View History", ctx.navigate_to("history"), ctx, primary=False, icon=ft.Icons.HISTORY),
            modern_button("Export Data", ctx.navigate_to("export"), ctx, primary=False, icon=ft.Icons.DOWNLOAD),
        ], spacing=16),
        ft.Container(height=8),
        ft.Text(
            "💡 ML models are initializing..." if not ctx.state.model_init_status.current else "✅ All systems ready",
            size=12,
            color=theme["warning"] if not ctx.state.model_init_status.current else theme["success"],
            italic=True,
        ),
    ]), ctx, padding=24)

    return ft.Column([
        ft.Text("Dashboard", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
        ft.Text("Welcome to your NEWRIFY dashboard", color=theme["text_secondary"]),
        ft.Container(height=32),
        stats_cards,
        ft.Container(height=24),
        visualization_cards,
        ft.Container(height=24),
        quick_actions,
    ], spacing=0)
