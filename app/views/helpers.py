"""Thin wrappers so views pass theme from ViewContext."""

from app.views.shared.buttons import create_modern_button as _btn, create_sidebar_item as _sidebar
from app.views.shared.cards import create_modern_card as _card
from app.views.shared.inputs import create_input_field as _input


def modern_card(child, ctx, **kwargs):
    return _card(child, ctx.get_theme(), **kwargs)


def modern_button(text, on_click, ctx, **kwargs):
    return _btn(text, on_click, ctx.get_theme(), **kwargs)


def sidebar_item(icon, text, on_click, ctx, active=False):
    return _sidebar(icon, text, on_click, ctx.get_theme(), active=active)


def input_field(label, ctx, **kwargs):
    return _input(label, ctx.get_theme(), **kwargs)
