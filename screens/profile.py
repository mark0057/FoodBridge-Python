import flet as ft

import services
from ui import CENTER, button, card, info_line, screen, txt

ROLE_NAMES = {"donor": "Food Donor", "ngo": "NGO Partner", "volunteer": "Volunteer"}


def avatar(app, radius=48):
    user = app.user or {}
    initial = (user.get("name") or "?")[:1].upper()
    url = services.avatar_url(user.get("avatar_path"))
    return ft.CircleAvatar(
        foreground_image_src=url,
        content=ft.Text(initial, size=radius * 0.8, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
        bgcolor=app.c["brand"],
        radius=radius,
    )


def build(app):
    c = app.c
    user = app.user or {}

    details = card(
        ft.Column(
            [
                info_line("Email", user.get("email"), c),
                info_line("Phone", user.get("phone"), c),
                info_line("Address", user.get("address"), c),
                info_line("Availability", user.get("availability"), c),
            ],
            spacing=8,
        ),
        c,
    )

    return screen(
        app,
        "Profile",
        [
            ft.Column(
                [
                    avatar(app),
                    txt(user.get("name") or "", 22, c["heading"], bold=True),
                    ft.Container(
                        content=txt(ROLE_NAMES.get(user.get("role"), "Member"), 12, "#FFFFFF", bold=True),
                        bgcolor=c["accent"],
                        border_radius=20,
                        padding=ft.Padding(left=12, top=4, right=12, bottom=4),
                    ),
                ],
                horizontal_alignment=CENTER,
                spacing=8,
            ),
            details,
            button("Edit Profile", lambda e: app.go("edit_profile"), c),
            button("Log Out", app.task(app.logout), c, outlined=True),
        ],
        on_back=app.go_role_home,
    )
