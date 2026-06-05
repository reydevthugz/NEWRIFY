import os
import threading
from datetime import datetime

import flet as ft

from app.views.helpers import modern_button


def build_export_view(ctx):
    theme = ctx.get_theme()
    progress_dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text("Exporting..."),
        content=ft.Column([
            ft.ProgressBar(width=400),
            ft.Text("Preparing export...", size=14, color=theme["text_secondary"]),
        ], tight=True, spacing=10),
        actions_alignment=ft.MainAxisAlignment.END,
    )

    def show_progress(message):
        progress_dialog.content.controls[1].value = message
        ctx.page.dialog = progress_dialog
        ctx.page.update()

    def hide_progress():
        ctx.page.dialog = None
        ctx.page.update()

    def export_pdf(e):
        try:
            show_progress("Creating export directory...")
            export_dir = os.path.join(os.path.expanduser("~"), "Documents", "NEWRIFY", "exports")
            os.makedirs(export_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(export_dir, f"analysis_history_{ctx.state.user_id.current}_{timestamp}.pdf")
            show_progress("Generating PDF report...")
            success, result = ctx.controllers.export.export_pdf(ctx.state.user_id.current, filename)
            hide_progress()
            if success:
                ctx.show_snackbar(f"PDF exported successfully to: {filename}", theme["success"])
                try:
                    os.startfile(export_dir)
                except Exception as ex:
                    ctx.show_snackbar(f"File exported but could not open folder: {str(ex)}", theme["warning"])
            else:
                ctx.show_snackbar(f"Export failed: {result}", theme["danger"])
        except Exception as ex:
            hide_progress()
            ctx.show_snackbar(f"Export error: {str(ex)}", theme["danger"])

    def export_csv(e):
        try:
            show_progress("Creating export directory...")
            export_dir = os.path.join(os.path.expanduser("~"), "Documents", "NEWRIFY", "exports")
            os.makedirs(export_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(export_dir, f"analysis_history_{ctx.state.user_id.current}_{timestamp}.csv")
            show_progress("Generating CSV file...")
            success, result = ctx.controllers.export.export_csv(ctx.state.user_id.current, filename)
            hide_progress()
            if success:
                ctx.show_snackbar(f"CSV exported successfully to: {filename}", theme["success"])
                try:
                    os.startfile(export_dir)
                except Exception as ex:
                    ctx.show_snackbar(f"File exported but could not open folder: {str(ex)}", theme["warning"])
            else:
                ctx.show_snackbar(f"Export failed: {result}", theme["danger"])
        except Exception as ex:
            hide_progress()
            ctx.show_snackbar(f"Export error: {str(ex)}", theme["danger"])

    return ft.Column([
        ft.Text("Export Options", size=24, weight=ft.FontWeight.BOLD, color=theme["text"]),
        ft.Text("Choose your preferred export format", color=theme["text_secondary"]),
        ft.Container(height=32),
        ft.Row([
            ft.Container(
                content=ft.Column([
                    ft.Icon(ft.Icons.PICTURE_AS_PDF, size=48, color=theme["primary"]),
                    ft.Container(height=16),
                    ft.Text("PDF Report", size=20, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Text("Comprehensive analysis report with charts and history", color=theme["text_secondary"]),
                    ft.Container(height=16),
                    modern_button("Export PDF", export_pdf, ctx, icon=ft.Icons.DOWNLOAD),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                padding=24, bgcolor=theme["bg_secondary"], border_radius=12, width=300,
            ),
            ft.Container(width=32),
            ft.Container(
                content=ft.Column([
                    ft.Icon(ft.Icons.TABLE_CHART, size=48, color=theme["accent"]),
                    ft.Container(height=16),
                    ft.Text("CSV Data", size=20, weight=ft.FontWeight.BOLD, color=theme["text"]),
                    ft.Text("Raw data export for spreadsheets", color=theme["text_secondary"]),
                    ft.Container(height=16),
                    modern_button("Export CSV", export_csv, ctx, icon=ft.Icons.DOWNLOAD),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                padding=24, bgcolor=theme["bg_secondary"], border_radius=12, width=300,
            ),
        ], alignment=ft.MainAxisAlignment.CENTER),
    ], spacing=0)
