import flet as ft
from flet import Icons

from app.views.shared.components import build_grid_overlay
from app.views.shared.theme import (
    AUTH_BG_BOTTOM,
    AUTH_BG_TOP,
    AUTH_CYAN,
    AUTH_GLOW_CYAN,
    AUTH_GLOW_PURPLE,
    AUTH_GRADIENT_END,
    AUTH_GRADIENT_START,
    AUTH_PURPLE,
    AUTH_TEXT,
)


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
                width=440, height=440, left=-120, top=120, border_radius=220,
                bgcolor=AUTH_GLOW_CYAN, blur=ft.Blur(100, 100, ft.BlurTileMode.CLAMP),
            ),
            ft.Container(
                width=380, height=380, right=-80, bottom=80, border_radius=190,
                bgcolor=AUTH_GLOW_PURPLE, blur=ft.Blur(100, 100, ft.BlurTileMode.CLAMP),
            ),
        ],
        expand=True,
    )


def create_app_header(theme, current_view_name):
    return ft.Container(
        content=ft.Row(
            [
                ft.Row([
                    ft.Container(
                        width=46, height=46, border_radius=14,
                        gradient=ft.LinearGradient(
                            begin=ft.Alignment.TOP_LEFT, end=ft.Alignment.BOTTOM_RIGHT,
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
                ], spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Text(current_view_name.replace("_", " ").title(), color=theme["text_secondary"], size=13),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        padding=ft.Padding(24, 20, 24, 20),
        bgcolor="transparent",
        border=ft.Border(bottom=ft.BorderSide(1, ft.Colors.with_opacity(0.12, AUTH_TEXT))),
    )
