import flet as ft

from app.views.helpers import modern_button, modern_card


def build_admin_view(ctx):
    theme = ctx.get_theme()
    users_container = ft.Container()

    def load_users():
        users_data = ctx.controllers.user.list_users()
        if not users_data:
            users_container.content = ft.Text("No users found", color=theme["text_secondary"])
        else:
            user_items = []
            for user in users_data:
                user_id, username, email, role, created_at, last_login, is_active = user
                status_color = theme["success"] if is_active else theme["danger"]
                status_text = "Active" if is_active else "Inactive"

                def make_toggle(uid, current_status):
                    def handler(e):
                        ctx.controllers.user.toggle_status(uid, current_status)
                        ctx.show_snackbar("User status updated", theme["success"])
                        load_users()
                    return handler

                user_items.append(
                    modern_card(ft.Row([
                        ft.Column([
                            ft.Text(username, size=16, weight=ft.FontWeight.BOLD, color=theme["text"]),
                            ft.Text(email, color=theme["text_secondary"], size=12),
                            ft.Text(f"Role: {role.title()}", color=theme["text"], size=12),
                        ], spacing=4),
                        ft.Column([
                            ft.Container(
                                content=ft.Text(status_text, color="white", size=10, weight=ft.FontWeight.BOLD),
                                bgcolor=status_color,
                                padding=ft.Padding.symmetric(horizontal=8, vertical=4),
                                border_radius=12,
                            ),
                            ft.TextButton(
                                "Toggle Status",
                                on_click=make_toggle(user_id, is_active),
                                style=ft.ButtonStyle(color=theme["primary"]),
                            ),
                        ], horizontal_alignment=ft.CrossAxisAlignment.END, spacing=8),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), ctx, padding=16)
                )
            users_container.content = ft.Column(user_items, spacing=12)
        ctx.page.update()

    load_users()
    return ft.Column([
        ft.Text("Admin Panel", size=32, weight=ft.FontWeight.BOLD, color=theme["text"]),
        ft.Text("Manage users and system settings", color=theme["text_secondary"]),
        ft.Container(height=32),
        modern_button("Refresh Users", lambda e: load_users(), ctx, primary=False, icon=ft.Icons.REFRESH),
        ft.Container(height=24),
        users_container,
    ], spacing=0)
