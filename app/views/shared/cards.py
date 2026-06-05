import flet as ft

from app.views.shared.theme import AUTH_TEXT


def create_modern_card(child, theme, padding=24, elevation=2, width=None):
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
            offset=ft.Offset(0, 14),
        ) if elevation > 0 else None,
        width=width,
    )
