import flet as ft

from ui import card, screen, txt

GENERAL = [
    ("What is FoodBridge?", "FoodBridge connects food donors with NGO partners and volunteers so that surplus food reaches people who need it instead of being wasted."),
    ("Is FoodBridge free?", "Yes. FoodBridge is free for donors, NGOs and volunteers."),
    ("How do I reset my password?", "On the login screen enter your email and tap “Forgot password?”. We'll email you a code – enter it with your new password."),
    ("How do I switch between light and dark mode?", "Tap the 🌙 / ☀️ button at the top of your dashboard."),
]

BY_ROLE = {
    "donor": [
        ("What food can I donate?", "Fresh, safely stored food that is still fit to eat. Always add when it was prepared and how long it stays good."),
        ("How do I add a donation?", "Open your dashboard and tap ➕ Add Donation. Fill in the food, quantity, timings and pickup address."),
        ("How do I know what happened to my donation?", "Open 📦 My Donations or 🔔 Notifications. You'll see when an NGO accepts it, when a volunteer is assigned and when it's delivered."),
        ("What is Smart NGO Matching?", "It ranks NGO partners by how close they are to your pickup area, how busy they are and how many donations they've completed. You can send your donation request to the best match."),
    ],
    "ngo": [
        ("How do I accept a donation?", "Open the Available tab on your dashboard and tap Accept. Donations where a donor requested your NGO are marked with ⭐."),
        ("How do I assign a volunteer?", "In the Accepted tab tap “Assign volunteer”, choose a volunteer and enter the pickup time."),
        ("Can I reject a donation?", "Yes. Tap Reject if you can't collect it safely or in time."),
    ],
    "volunteer": [
        ("How do I get pickups?", "NGO partners assign pickups to you. They'll appear under “My pickups” and in Notifications."),
        ("How do I update a pickup?", "Tap “Mark picked up” after collecting the food and “Mark delivered” once it reaches the NGO or the people it's meant for."),
        ("Who do I contact about a pickup?", "Each pickup shows the donor's phone number and the pickup address."),
    ],
}


def build(app):
    c = app.c
    role = (app.user or {}).get("role", "donor")
    questions = BY_ROLE.get(role, BY_ROLE["donor"]) + GENERAL

    tiles = [
        card(
            ft.ExpansionTile(
                title=ft.Text(q, weight=ft.FontWeight.BOLD, color=c["heading"]),
                controls=[ft.Container(content=txt(a, 14, c["muted"]), padding=ft.Padding(left=16, top=0, right=16, bottom=14))],
            ),
            c,
            padding=0,
        )
        for q, a in questions
    ]

    return screen(
        app,
        "Help & FAQ",
        [txt("Tap a question to see the answer.", 14, c["muted"]), *tiles],
        on_back=app.go_role_home,
    )
