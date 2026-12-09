"""Notifications built from the latest status of the user's donations."""

import flet as ft

import services
from theme import STATUS_COLORS
from ui import card, empty_state, loading, screen, short_date, txt

ICONS = {"pending": "🕒", "accepted": "✅", "rejected": "❌", "assigned": "🚴", "picked_up": "📦", "delivered": "🎉"}


def message_for(role, d, user_id):
    food = d.get("food_name") or "a donation"
    status = d.get("status")
    if role == "ngo":
        if status == "pending":
            if d.get("preferred_ngo_id") == user_id:
                return f"A donor specially requested your NGO for “{food}”."
            return f"New donation available: “{food}” ({d.get('quantity')} servings)."
        return {
            "accepted": f"You accepted “{food}”. Assign a volunteer next.",
            "rejected": f"You rejected “{food}”.",
            "assigned": f"Volunteer assigned for “{food}” – pickup {d.get('pickup_time') or 'scheduled'}.",
            "picked_up": f"“{food}” has been picked up by the volunteer.",
            "delivered": f"“{food}” was delivered. Great work!",
        }.get(status)
    if role == "volunteer":
        return {
            "assigned": f"New pickup assigned: “{food}” at {d.get('pickup_address')} – {d.get('pickup_time') or ''}.",
            "picked_up": f"Don't forget to deliver “{food}”.",
            "delivered": f"Thanks! You delivered “{food}”.",
        }.get(status)
    return {
        "pending": f"“{food}” is waiting for an NGO to accept it.",
        "accepted": f"Good news! An NGO accepted “{food}”.",
        "rejected": f"“{food}” was not accepted. You can list it again.",
        "assigned": f"A volunteer will collect “{food}” – {d.get('pickup_time') or 'time to be confirmed'}.",
        "picked_up": f"“{food}” has been picked up.",
        "delivered": f"“{food}” was delivered to people in need. Thank you! 💚",
    }.get(status)


def build(app):
    c = app.c
    user = app.user or {}
    body = ft.Column([loading(c)], spacing=10)

    async def load():
        try:
            rows = await app.call(services.donations_for_user, user)
        except Exception as error:
            body.controls = [empty_state(f"Could not load notifications.\n{services.error_text(error)}", c)]
            app.page.update()
            return
        seen = set()
        items = []
        for d in sorted(rows, key=lambda r: r.get("updated_at") or r.get("created_at") or "", reverse=True):
            if d.get("id") in seen:
                continue
            seen.add(d.get("id"))
            text = message_for(user.get("role"), d, user.get("id"))
            if text:
                items.append((d, text))

        if not items:
            body.controls = [empty_state("You're all caught up! 🔔", c)]
        else:
            body.controls = [
                card(
                    ft.Row(
                        [
                            ft.Container(
                                content=txt(ICONS.get(d.get("status"), "🔔"), 20),
                                width=42,
                                height=42,
                                border_radius=21,
                                bgcolor=c["soft"],
                                alignment=ft.Alignment.CENTER,
                                border=ft.Border.all(2, STATUS_COLORS.get(d.get("status"), c["border"])),
                            ),
                            ft.Column(
                                [txt(text, 14, c["text"]), txt(short_date(d.get("updated_at") or d.get("created_at")), 11, c["subtle"])],
                                spacing=3,
                                expand=True,
                            ),
                        ],
                        spacing=12,
                    ),
                    c,
                    padding=14,
                )
                for d, text in items[:50]
            ]
        app.page.update()

    app.on_ready(load)
    return screen(app, "Notifications", [body], on_back=app.go_role_home)
