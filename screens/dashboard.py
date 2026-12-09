"""Food Donor dashboard."""

import flet as ft

import services
from ui import CENTER, card, role_menu, theme_toggle, txt


def build(app):
    c = app.c
    user = app.user or {}
    first_name = (user.get("name") or "there").split(" ")[0]

    total = txt("–", 22, c["heading"], bold=True)
    pending = txt("–", 22, c["heading"], bold=True)
    delivered = txt("–", 22, c["heading"], bold=True)

    def stat(label, value_text):
        return ft.Container(
            content=ft.Column([value_text, txt(label, 12, c["muted"])], horizontal_alignment=CENTER, spacing=2),
            bgcolor=c["card"],
            border_radius=16,
            padding=14,
            expand=True,
        )

    def action(emoji, title, description, on_click):
        return card(
            ft.Row(
                [
                    ft.Container(
                        content=txt(emoji, 26),
                        width=52,
                        height=52,
                        border_radius=14,
                        bgcolor=c["soft"],
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Column([txt(title, 16, c["heading"], bold=True), txt(description, 12, c["muted"])], spacing=3, expand=True),
                    txt("→", 22, c["accent"], bold=True),
                ],
                spacing=14,
                vertical_alignment=CENTER,
            ),
            c,
            on_click=on_click,
        )

    async def load_stats():
        try:
            rows = await app.call(services.donor_donations, user["id"])
        except Exception as error:
            print("Dashboard stats error:", services.error_text(error))
            return
        total.value = str(len(rows))
        pending.value = str(sum(1 for r in rows if r.get("status") == "pending"))
        delivered.value = str(sum(1 for r in rows if r.get("status") == "delivered"))
        app.page.update()

    app.on_ready(load_stats)

    hero = ft.Container(
        bgcolor=c["brand"],
        border_radius=22,
        padding=20,
        content=ft.Column(
            [
                txt(f"Hi, {first_name} 👋", 24, "#FFFFFF", bold=True),
                txt("Ready to give good food a second chance today?", 14, c["hero_text"]),
            ],
            spacing=6,
        ),
    )

    return ft.Column(
        [
            ft.Row(
                [txt("FoodBridge", 22, c["heading"], bold=True, align=None), ft.Container(expand=True), theme_toggle(app), role_menu(app)],
                vertical_alignment=CENTER,
            ),
            ft.Column(
                [
                    hero,
                    ft.Row([stat("Donations", total), stat("Pending", pending), stat("Delivered", delivered)], spacing=8),
                    txt("Quick actions", 18, c["heading"], bold=True),
                    action("➕", "Add Donation", "List surplus food for pickup.", lambda e: app.go("add_donation")),
                    action("📦", "My Donations", "Track the status of your donations.", lambda e: app.go("my_donations")),
                    action("🎯", "Smart NGO Matching", "Find the best NGO for your food.", lambda e: app.go("smart_ngo")),
                    action("📊", "Impact Analytics", "See the difference you're making.", lambda e: app.go("impact_analytics")),
                    action("💬", "FoodBridge Assistant", "Ask the chatbot for quick help.", lambda e: app.go("chatbot")),
                ],
                spacing=12,
                scroll=ft.ScrollMode.AUTO,
                expand=True,
            ),
        ],
        spacing=16,
        expand=True,
    )
