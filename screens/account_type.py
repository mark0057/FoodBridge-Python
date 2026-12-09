import flet as ft

from ui import CENTER, card, screen, txt

ROLES = [
    ("donor", "🍽️", "Food Donor", "Restaurants, hotels and event organisers with surplus food."),
    ("ngo", "🏢", "NGO Partner", "Organisations that accept donations and coordinate distribution."),
    ("volunteer", "🚴", "Volunteer", "People who help collect and deliver food."),
]


def build(app):
    c = app.c

    def choose(role):
        app.selected_role = role
        app.registration_back = "account_type"
        app.go("registration")

    cards = [
        card(
            ft.Row(
                [
                    txt(emoji, 32),
                    ft.Column([txt(title, 17, c["heading"], bold=True), txt(desc, 13, c["muted"])], spacing=4, expand=True),
                    txt("→", 24, c["accent"], bold=True),
                ],
                spacing=14,
                vertical_alignment=CENTER,
            ),
            c,
            padding=18,
            on_click=lambda e, r=role: choose(r),
        )
        for role, emoji, title, desc in ROLES
    ]

    return screen(
        app,
        "Choose account type",
        [txt("How would you like to use FoodBridge?", 15, c["muted"]), *cards],
        on_back=lambda: app.go("home"),
    )
