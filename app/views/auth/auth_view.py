import flet as ft
from flet import Icons

from app.utils.constants import PrimitiveRef
from app.views.shared.components import (
    build_card_header,
    build_glass_card,
    create_auth_gradient_button,
    create_auth_text_field,
    wrap_auth_screen,
)
from app.views.shared.theme import AUTH_CYAN, AUTH_PURPLE, AUTH_TEXT_MUTED


def build_auth_view(ctx):
    theme = ctx.get_theme()
    username_field = create_auth_text_field("Full Name", prefix_icon=Icons.PERSON_OUTLINE, hint_text="Your display name")
    email_field = create_auth_text_field("Email Address", prefix_icon=Icons.MAIL_OUTLINE, hint_text="you@example.com")
    password_field = create_auth_text_field("Password", password=True, prefix_icon=Icons.LOCK_OUTLINE, hint_text="At least 6 characters")
    confirm_password_field = create_auth_text_field("Confirm Password", password=True, prefix_icon=Icons.LOCK_OUTLINE, hint_text="Re-enter your password")
    login_username = create_auth_text_field("Email Address", prefix_icon=Icons.MAIL_OUTLINE, hint_text="Username or email")
    login_password = create_auth_text_field("Password", password=True, prefix_icon=Icons.LOCK_OUTLINE)

    is_login = PrimitiveRef(True)
    auth_card_host = ft.Container()

    def toggle_mode(e):
        is_login.current = not is_login.current
        update_auth_form()

    def handle_forgot_password(e):
        ctx.show_snackbar("Password reset is not configured. Contact your administrator.", theme["warning"])

    def handle_login(e):
        ok, errors, result = ctx.controllers.auth.login(login_username.value, login_password.value)
        if errors:
            ctx.show_snackbar(list(errors.values())[0], theme["danger"])
            return
        if ok and result:
            ctx.state.user_id.current = result[0]
            ctx.state.user_role.current = result[1]
            ctx.state.username.current = login_username.value
            ctx.state.theme.current = result[2] or "light"
            ctx.page.theme_mode = ft.ThemeMode.DARK if ctx.state.theme.current == "dark" else ft.ThemeMode.LIGHT
            ctx.controllers.auth.log_action(ctx.state.user_id.current, "login", f"User {ctx.state.username.current} logged in")
            ctx.show_snackbar(f"Welcome back, {ctx.state.username.current}!", theme["success"])
            ctx.show_main_app()

    def handle_register(e):
        ok, errors, user_id = ctx.controllers.auth.register(
            username_field.value, email_field.value, password_field.value, confirm_password_field.value
        )
        if errors:
            ctx.show_snackbar(list(errors.values())[0], theme["danger"])
            return
        if ok and user_id:
            ctx.state.user_id.current = user_id
            ctx.state.user_role.current = "user"
            ctx.state.username.current = username_field.value
            ctx.state.theme.current = "light"
            ctx.controllers.auth.log_action(ctx.state.user_id.current, "register", f"New user registered: {ctx.state.username.current}")
            ctx.show_snackbar(f"Welcome, {ctx.state.username.current}!", theme["success"])
            ctx.state.current_view.current = "dashboard"
            ctx.show_main_app()

    def update_auth_form():
        if is_login.current:
            password_label_row = ft.Row([
                ft.Text("Password", size=13, color=AUTH_TEXT_MUTED),
                ft.Container(expand=True),
                ft.TextButton("Forgot password?", on_click=handle_forgot_password, style=ft.ButtonStyle(color=AUTH_CYAN, padding=ft.Padding(0, 0, 0, 0))),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER)
            login_password.label = None
            form_fields = ft.Column([
                build_card_header("Welcome back", "Enter your details to access your account"),
                login_username,
                ft.Container(height=16),
                password_label_row,
                login_password,
                ft.Container(height=24),
                create_auth_gradient_button("Sign In →", handle_login),
                ft.Container(height=20),
                ft.Row([
                    ft.Text("Don't have an account? ", color=AUTH_TEXT_MUTED, size=13),
                    ft.TextButton("Sign Up", on_click=toggle_mode, style=ft.ButtonStyle(color=AUTH_PURPLE)),
                ], alignment=ft.MainAxisAlignment.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.STRETCH, spacing=0)
        else:
            form_fields = ft.Column([
                build_card_header("Create an account", "Join NEWRIFY to start verifying content"),
                username_field,
                ft.Container(height=14),
                email_field,
                ft.Container(height=14),
                password_field,
                ft.Container(height=14),
                confirm_password_field,
                ft.Container(height=24),
                create_auth_gradient_button("Create Account →", handle_register),
                ft.Container(height=20),
                ft.Row([
                    ft.Text("Already have an account? ", color=AUTH_TEXT_MUTED, size=13),
                    ft.TextButton("Log In", on_click=toggle_mode, style=ft.ButtonStyle(color=AUTH_CYAN)),
                ], alignment=ft.MainAxisAlignment.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.STRETCH, spacing=0)
        auth_card_host.content = build_glass_card(form_fields)
        ctx.page.update()

    update_auth_form()
    return wrap_auth_screen(auth_card_host)
