"""Landing page (the big return(...) block at the bottom of App.js)."""

import flet as ft

from ui import BOLD, CENTER, button, card, theme_toggle, txt

TC = ft.TextAlign.CENTER


def build(app):
    c = app.c

    def start_registration(role):
        app.selected_role = role
        app.registration_back = "home"
        app.go("registration")

    def impact_card(emoji, title, caption):
        return ft.Container(
            content=ft.Column(
                [txt(emoji, 27), txt(title, 13, c["heading"], bold=True), txt(caption, 11, c["muted"], align=TC)],
                horizontal_alignment=CENTER,
                spacing=4,
            ),
            bgcolor=c["card"],
            border_radius=16,
            padding=ft.Padding(left=5, top=18, right=5, bottom=18),
            expand=True,
        )

    def step_card(number, title, description):
        return card(
            ft.Row(
                [
                    ft.Container(
                        content=txt(number, 17, "#FFFFFF", bold=True),
                        width=38,
                        height=38,
                        border_radius=19,
                        bgcolor=c["brand"],
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Column(
                        [txt(title, 16, c["heading"], bold=True), txt(description, 13, c["muted"])],
                        spacing=5,
                        expand=True,
                    ),
                ],
                spacing=14,
                vertical_alignment=CENTER,
            ),
            c,
        )

    def role_card(emoji, title, description, role):
        return card(
            ft.Row(
                [
                    txt(emoji, 30),
                    ft.Column(
                        [txt(title, 16, c["heading"], bold=True), txt(description, 12, c["muted"])],
                        spacing=4,
                        expand=True,
                    ),
                    txt("→", 24, c["accent"], bold=True),
                ],
                spacing=14,
                vertical_alignment=CENTER,
            ),
            c,
            padding=17,
            on_click=lambda e: start_registration(role),
        )

    def section(title, subtitle, *children):
        return ft.Column(
            [txt(title, 24, c["heading"], bold=True), txt(subtitle, 14, c["muted"]), *children],
            spacing=10,
        )

    header = ft.Row(
        [
            ft.Container(
                content=txt("🌿", 25),
                width=46,
                height=46,
                bgcolor=c["brand"],
                border_radius=14,
                alignment=ft.Alignment.CENTER,
            ),
            txt("FoodBridge", 25, c["heading"], bold=True),
            ft.Container(expand=True),
            theme_toggle(app),
        ],
        spacing=12,
        vertical_alignment=CENTER,
    )

    hero = ft.Container(
        bgcolor=c["brand"],
        border_radius=26,
        padding=24,
        content=ft.Column(
            [
                ft.Text("FOOD RESCUE • COMMUNITY IMPACT", size=10, weight=BOLD, color="#E9A66C"),
                txt("Good food deserves a second chance.", 32, "#FFFFFF", bold=True),
                txt(
                    "Connecting surplus food with communities that need it. "
                    "Together, we can make a difference.",
                    15,
                    c["hero_text"],
                ),
                ft.Container(
                    content=ft.Row(
                        [txt("🥗", 45), txt("→", 28, "#E9A66C"), txt("🤝", 45)],
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=15,
                    ),
                    bgcolor=c["brand_soft"],
                    border_radius=20,
                    padding=20,
                ),
                txt("From surplus to someone's next meal.", 12, c["hero_text"], align=TC),
                button("Get Started →", lambda e: app.go("account_type"), c),
                ft.Container(
                    content=ft.Text(
                        spans=[
                            ft.TextSpan("Already have an account? ", ft.TextStyle(color="#E1EAE3", size=13)),
                            ft.TextSpan("Log in", ft.TextStyle(color=c["accent_light"], size=13, weight=BOLD)),
                        ],
                        text_align=TC,
                    ),
                    alignment=ft.Alignment.CENTER,
                    on_click=lambda e: app.go("login"),
                ),
            ],
            spacing=16,
        ),
    )

    mission = ft.Column(
        [
            txt("Our Mission", 24, c["heading"], bold=True, align=TC),
            txt(
                "A little less waste. A little more hope. Every rescued meal can make a difference.",
                14,
                c["muted"],
                align=TC,
            ),
        ],
        horizontal_alignment=CENTER,
    )

    impact = section(
        "Our Impact",
        "Every contribution creates a positive change.",
        ft.Row(
            [
                impact_card("🍱", "Meals", "Rescued"),
                impact_card("🤝", "Donations", "Completed"),
                impact_card("👥", "Community", "Members"),
            ],
            spacing=8,
        ),
        txt("Our impact starts with you. Every rescued meal makes a difference.", 11, c["subtle"]),
    )

    how = section(
        "How FoodBridge Works",
        "Three simple steps towards a better tomorrow.",
        step_card("1", "Donate Food 🍲", "Restaurants list their suitable surplus food on FoodBridge."),
        step_card("2", "Connect with NGOs 🏢", "NGOs discover available donations and coordinate collection."),
        step_card("3", "Deliver with Care 🚚", "Volunteers help transport donations for distribution."),
    )

    join = section(
        "Join Our Mission",
        "Everyone has a role in reducing food waste.",
        role_card("🍽️", "Food Donor", "Donate suitable surplus food.", "donor"),
        role_card("🏢", "NGO Partner", "Accept donations and coordinate distribution.", "ngo"),
        role_card("🚴", "Volunteer", "Help collect and deliver food.", "volunteer"),
    )

    safety = card(
        ft.Column(
            [
                txt("🛡️", 35),
                txt("Our Food Safety Promise", 19, c["heading"], bold=True, align=TC),
                txt(
                    "Responsible food collection and distribution matter. We focus on preparation "
                    "details, storage information and timely collection.",
                    13,
                    c["muted"],
                    align=TC,
                ),
            ],
            horizontal_alignment=CENTER,
        ),
        c,
        padding=22,
        bgcolor=c["soft"],
    )

    footer = ft.Column(
        [
            txt("FoodBridge", 23, c["heading"], bold=True),
            txt("Turning Surplus into Smiles.", 14, "#E18440", bold=True),
            txt("Together for a better tomorrow.", 11, c["subtle"]),
        ],
        horizontal_alignment=CENTER,
        spacing=5,
    )

    return ft.Column(
        [header, hero, mission, impact, how, join, safety, ft.Container(footer, alignment=ft.Alignment.CENTER)],
        spacing=30,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
