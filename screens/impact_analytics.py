"""Impact analytics: meals rescued, completed donations and community size."""

import flet as ft

import services
from theme import STATUS_COLORS, STATUS_LABELS
from ui import CENTER, card, empty_state, loading, screen, txt


def build(app):
    c = app.c
    user = app.user or {}
    body = ft.Column([loading(c)], spacing=12)

    def big_stat(emoji, value, label):
        return ft.Container(
            content=ft.Column(
                [txt(emoji, 26), txt(f"{value:,}", 24, c["heading"], bold=True), txt(label, 12, c["muted"], align=ft.TextAlign.CENTER)],
                horizontal_alignment=CENTER,
                spacing=2,
            ),
            bgcolor=c["card"],
            border_radius=16,
            padding=14,
            expand=True,
        )

    def bar(label, value, total, color):
        fraction = (value / total) if total else 0
        return ft.Column(
            [
                ft.Row([txt(label, 13, c["text"], bold=True), ft.Container(expand=True), txt(str(value), 13, c["muted"])]),
                ft.ProgressBar(value=fraction, color=color, bgcolor=c["soft"], bar_height=8),
            ],
            spacing=4,
        )

    async def personal_numbers():
        rows = await app.call(services.donations_for_user, user)
        role = user.get("role")
        if role == "ngo":
            mine = [r for r in rows if r.get("ngo_id") == user["id"]]
            delivered = [r for r in mine if r.get("status") == "delivered"]
            return f"Your NGO accepted {len([r for r in mine if r.get('status') != 'rejected'])} donations and completed {len(delivered)}, serving {sum(r.get('quantity') or 0 for r in delivered):,} meals."
        if role == "volunteer":
            delivered = [r for r in rows if r.get("status") == "delivered"]
            return f"You completed {len(delivered)} deliveries carrying {sum(r.get('quantity') or 0 for r in delivered):,} meals."
        delivered = [r for r in rows if r.get("status") == "delivered"]
        return f"You listed {len(rows)} donations. {len(delivered)} were delivered, rescuing {sum(r.get('quantity') or 0 for r in delivered):,} meals."

    async def load():
        try:
            stats = await app.call(services.impact_stats)
            personal = await personal_numbers()
        except Exception as error:
            body.controls = [empty_state(f"Could not load analytics.\n{services.error_text(error)}", c)]
            app.page.update()
            return

        by_status = stats.get("by_status") or {}
        total = stats.get("total_donations") or 0
        members = stats.get("members") or {}

        body.controls = [
            card(txt(personal, 14, "#FFFFFF"), c, bgcolor=c["brand"]),
            ft.Row(
                [
                    big_stat("🍱", stats.get("meals_rescued") or 0, "Meals\nrescued"),
                    big_stat("✅", stats.get("completed_donations") or 0, "Donations\ncompleted"),
                    big_stat("👥", sum(members.values()) if members else 0, "Community\nmembers"),
                ],
                spacing=8,
            ),
            txt("Donations by status", 18, c["heading"], bold=True),
            card(
                ft.Column(
                    [bar(STATUS_LABELS[s], by_status.get(s, 0), total, STATUS_COLORS[s]) for s in STATUS_LABELS],
                    spacing=12,
                ),
                c,
            )
            if total
            else empty_state("No donations recorded yet.", c),
            txt("Community", 18, c["heading"], bold=True),
            card(
                ft.Column(
                    [
                        bar("🍽️ Food Donors", members.get("donor", 0), sum(members.values()), c["accent"]),
                        bar("🏢 NGO Partners", members.get("ngo", 0), sum(members.values()), STATUS_COLORS["accepted"]),
                        bar("🚴 Volunteers", members.get("volunteer", 0), sum(members.values()), STATUS_COLORS["delivered"]),
                    ],
                    spacing=12,
                ),
                c,
            ),
        ]
        app.page.update()

    app.on_ready(load)
    return screen(app, "Impact Analytics", [body], on_back=app.go_role_home)
