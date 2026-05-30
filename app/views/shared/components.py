"""Reusable Flet controls for the NEWRIFY login and signup screens."""

import flet as ft
from flet import Icons

from app.views.shared.theme import (
    AUTH_BG_BOTTOM,
    AUTH_BG_TOP,
    AUTH_CARD_BG,
    AUTH_CARD_BORDER,
    AUTH_CYAN,
    AUTH_GLOW_CYAN,
    AUTH_GLOW_PURPLE,
    AUTH_GRADIENT_END,
    AUTH_GRADIENT_START,
    AUTH_HEADER_BG,
    AUTH_INPUT_BG,
    AUTH_INPUT_BORDER,
    AUTH_INPUT_FOCUS,
    AUTH_PLACEHOLDER,
    AUTH_PURPLE,
    AUTH_TEXT,
    AUTH_TEXT_MUTED,
)


def build_grid_overlay() -> ft.Control:
    """Subtle grid lines over the auth background."""
    h_lines = [
        ft.Container(
            height=1,
            bgcolor=ft.Colors.with_opacity(0.045, "#ffffff"),
            expand=True,
        )
        for _ in range(28)
    ]
    v_lines = [
        ft.Container(
            width=1,
            bgcolor=ft.Colors.with_opacity(0.045, "#ffffff"),
            expand=True,
        )
        for _ in range(40)
    ]
    return ft.Stack(
        controls=[
            ft.Container(
                content=ft.Column(h_lines, spacing=35),
                expand=True,
                padding=0,
            ),
            ft.Container(
                content=ft.Row(v_lines, spacing=35),
                expand=True,
                padding=0,
            ),
        ],
        expand=True,
    )


def build_auth_background() -> ft.Control:
    """Deep navy gradient with grid and side glows."""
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
                width=420,
                height=420,
                left=-120,
                top=120,
                border_radius=210,
                bgcolor=AUTH_GLOW_CYAN,
                blur=ft.Blur(80, 80, ft.BlurTileMode.CLAMP),
            ),
            ft.Container(
                width=380,
                height=380,
                right=-80,
                bottom=80,
                border_radius=190,
                bgcolor=AUTH_GLOW_PURPLE,
                blur=ft.Blur(80, 80, ft.BlurTileMode.CLAMP),
            ),
        ],
        expand=True,
    )


def build_shield_logo(size: int = 28, box_size: int = 48) -> ft.Control:
    """Shield icon inside a cyan-to-purple gradient square."""
    return ft.Container(
        width=box_size,
        height=box_size,
        border_radius=12,
        gradient=ft.LinearGradient(
            begin=ft.Alignment.TOP_LEFT,
            end=ft.Alignment.BOTTOM_RIGHT,
            colors=[AUTH_GRADIENT_START, AUTH_GRADIENT_END],
        ),
        alignment=ft.Alignment.CENTER,
        content=ft.Icon(Icons.SHIELD, color="white", size=size),
    )


def build_auth_header() -> ft.Control:
    """Top bar with NEWRIFY branding."""
    return ft.Container(
        height=64,
        bgcolor=AUTH_HEADER_BG,
        border=ft.Border.only(bottom=ft.BorderSide(1, ft.Colors.with_opacity(0.08, "#ffffff"))),
        padding=ft.Padding.symmetric(horizontal=32, vertical=12),
        content=ft.Row(
            [
                build_shield_logo(size=22, box_size=40),
                ft.Row(
                    [
                        ft.Text("NEW", size=20, weight=ft.FontWeight.BOLD, color=AUTH_CYAN),
                        ft.Text("RIFY", size=20, weight=ft.FontWeight.BOLD, color=AUTH_PURPLE),
                    ],
                    spacing=0,
                ),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


def create_auth_text_field(
    label: str,
    *,
    password: bool = False,
    prefix_icon=None,
    hint_text: str | None = None,
) -> ft.TextField:
    """Rounded dark input styled for auth screens."""
    return ft.TextField(
        label=label,
        hint_text=hint_text,
        password=password,
        can_reveal_password=password,
        border_radius=10,
        filled=True,
        bgcolor=ft.Colors.with_opacity(0.9, "#0f1426"),
        border_color=ft.Colors.with_opacity(0.35, "#64748b"),
        focused_border_color=AUTH_INPUT_FOCUS,
        label_style=ft.TextStyle(color=AUTH_TEXT_MUTED, size=13),
        hint_style=ft.TextStyle(color=AUTH_PLACEHOLDER, size=13),
        text_style=ft.TextStyle(color=AUTH_TEXT, size=14),
        prefix_icon=prefix_icon,
        content_padding=ft.Padding.symmetric(horizontal=14, vertical=14),
    )


def create_auth_gradient_button(text: str, on_click) -> ft.Control:
    """Full-width cyan-to-purple gradient primary button."""
    def wrap_event(handler):
        if handler is None:
            return None
        def _wrapped(e):
            try:
                return handler(e)
            except Exception as ex:
                import traceback
                print(f"[ERROR] Auth button handler {getattr(handler, '__name__', str(handler))} raised: {ex}")
                traceback.print_exc()
        return _wrapped

    return ft.Container(
        content=ft.Text(
            text,
            color="white",
            size=15,
            weight=ft.FontWeight.W_600,
            text_align=ft.TextAlign.CENTER,
        ),
        alignment=ft.Alignment.CENTER,
        height=50,
        border_radius=12,
        gradient=ft.LinearGradient(
            begin=ft.Alignment.CENTER_LEFT,
            end=ft.Alignment.CENTER_RIGHT,
            colors=[AUTH_GRADIENT_START, AUTH_GRADIENT_END],
        ),
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=18,
            color=ft.Colors.with_opacity(0.35, AUTH_GRADIENT_END),
            offset=ft.Offset(0, 6),
        ),
        on_click=wrap_event(on_click),
        ink=True,
    )


def build_glass_card(content: ft.Control, width: float = 440) -> ft.Control:
    """Glassmorphism card wrapper for login/signup forms."""
    return ft.Container(
        content=content,
        width=width,
        padding=ft.Padding.symmetric(horizontal=36, vertical=40),
        border_radius=20,
        bgcolor=ft.Colors.with_opacity(0.72, "#14182d"),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.18, "#94a3b8")),
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=40,
            color=ft.Colors.with_opacity(0.45, "#000000"),
            offset=ft.Offset(0, 12),
        ),
    )


def build_card_header(title: str, subtitle: str) -> ft.Control:
    """Shield icon, title, and subtitle at the top of the auth card."""
    return ft.Column(
        [
            build_shield_logo(),
            ft.Container(height=20),
            ft.Text(
                title,
                size=26,
                weight=ft.FontWeight.BOLD,
                color=AUTH_TEXT,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Container(height=8),
            ft.Text(
                subtitle,
                size=14,
                color=AUTH_TEXT_MUTED,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Container(height=28),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=0,
    )


def build_auth_page_shell(body: ft.Control) -> ft.Control:
    """Full-page auth layout: background, header, centered card area."""
    return ft.Column(
        [
            build_auth_header(),
            ft.Container(
                content=body,
                expand=True,
                alignment=ft.Alignment.CENTER,
                padding=ft.Padding.symmetric(horizontal=24, vertical=32),
            ),
        ],
        spacing=0,
        expand=True,
    )


def wrap_auth_screen(form_container: ft.Control) -> ft.Control:
    """Stack background behind header + centered form."""
    return ft.Stack(
        controls=[
            build_auth_background(),
            build_auth_page_shell(form_container),
        ],
        expand=True,
    )
