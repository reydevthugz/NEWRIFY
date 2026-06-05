import flet as ft

from app.views.shared.theme import AUTH_CARD_BG, AUTH_CYAN, AUTH_GRADIENT_END, AUTH_GRADIENT_START, AUTH_TEXT, AUTH_TEXT_MUTED


def wrap_event(handler):
    if handler is None:
        return None

    def _wrapped(e):
        try:
            return handler(e)
        except Exception as ex:
            import traceback
            print(f"[ERROR] Event handler {getattr(handler, '__name__', str(handler))} raised: {ex}")
            traceback.print_exc()

    return _wrapped


def create_modern_button(text, on_click, theme, primary=True, width=None, icon=None):
    button_content = [
        ft.Icon(icon, color="white" if primary else theme["primary"], size=18) if icon else None,
        ft.Text(text, color="white" if primary else theme["text"], size=14, weight=ft.FontWeight.W_600),
    ]
    if icon is None:
        button_content = [button_content[1]]
    if primary:
        return ft.Container(
            content=ft.Row(button_content, spacing=10, alignment=ft.MainAxisAlignment.CENTER),
            alignment=ft.Alignment.CENTER,
            width=width,
            height=50,
            padding=ft.Padding.symmetric(horizontal=24),
            border_radius=14,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.CENTER_LEFT,
                end=ft.Alignment.CENTER_RIGHT,
                colors=[AUTH_GRADIENT_START, AUTH_GRADIENT_END],
            ),
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=24,
                color=ft.Colors.with_opacity(0.28, AUTH_GRADIENT_END),
                offset=ft.Offset(0, 10),
            ),
            on_click=wrap_event(on_click),
            ink=True,
        )
    return ft.Container(
        content=ft.Row(button_content, spacing=10, alignment=ft.MainAxisAlignment.CENTER),
        alignment=ft.Alignment.CENTER,
        width=width,
        height=50,
        padding=ft.Padding.symmetric(horizontal=24),
        border_radius=14,
        bgcolor=theme["bg_secondary"],
        border=ft.Border.all(1, ft.Colors.with_opacity(0.24, AUTH_CYAN)),
        on_click=wrap_event(on_click),
        ink=True,
    )


def create_sidebar_item(icon, text, on_click, theme, active=False):
    return ft.Container(
        content=ft.Row([
            ft.Icon(icon, color=AUTH_CYAN if active else AUTH_TEXT_MUTED, size=20),
            ft.Text(text, color=AUTH_TEXT if active else AUTH_TEXT_MUTED, weight=ft.FontWeight.W_500 if active else ft.FontWeight.NORMAL),
        ], spacing=12),
        padding=ft.Padding.symmetric(horizontal=18, vertical=14),
        border_radius=14,
        bgcolor=AUTH_CARD_BG if active else "transparent",
        border=ft.Border(left=ft.BorderSide(4, AUTH_GRADIENT_START if active else "transparent")),
        on_click=wrap_event(on_click),
        ink=True,
    )
