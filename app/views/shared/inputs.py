import flet as ft

from app.views.shared.theme import AUTH_INPUT_BG, AUTH_INPUT_BORDER, AUTH_INPUT_FOCUS, AUTH_TEXT, AUTH_TEXT_MUTED


def create_input_field(label, theme, password=False, multiline=False, prefix_icon=None):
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
        content_padding=ft.Padding.symmetric(horizontal=18, vertical=14),
    )
