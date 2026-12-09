import flet as ft

import services
from ui import BOLD, card, empty_state, info_line, loading, screen, short_date, status_chip, txt


def donation_card(d, c, people, extra=None):
    ngo = people.get(d.get("ngo_id"), {})
    volunteer = people.get(d.get("volunteer_id"), {})
    rows = [
        ft.Row(
            [ft.Text(d.get("food_name") or "Donation", size=16, weight=BOLD, color=c["heading"], expand=True), status_chip(d.get("status"))]
        ),
        info_line("Quantity", f"{d.get('quantity')} servings · {d.get('food_type') or ''}", c),
        info_line("Best before", d.get("best_before"), c),
        info_line("Pickup", d.get("pickup_address"), c),
        info_line("NGO", ngo.get("name"), c),
        info_line("Volunteer", volunteer.get("name"), c),
        info_line("Pickup time", d.get("pickup_time"), c),
        txt(f"Listed {short_date(d.get('created_at'))}", 11, c["subtle"]),
    ]
    if extra:
        rows.append(extra)
    return card(ft.Column(rows, spacing=6), c)


def build(app):
    c = app.c
    body = ft.Column([loading(c)], spacing=12)

    async def load():
        try:
            rows = await app.call(services.donor_donations, app.user["id"])
            ids = [r.get("ngo_id") for r in rows] + [r.get("volunteer_id") for r in rows]
            people = await app.call(services.profiles_by_ids, ids)
        except Exception as error:
            body.controls = [empty_state(f"Could not load donations.\n{services.error_text(error)}", c)]
            app.page.update()
            return
        if not rows:
            body.controls = [empty_state("You haven't donated yet. Tap ➕ Add Donation on your dashboard.", c)]
        else:
            body.controls = [donation_card(d, c, people) for d in rows]
        app.page.update()

    app.on_ready(load)

    return screen(
        app,
        "My Donations",
        [body],
        on_back=lambda: app.go("dashboard"),
        trailing=[ft.IconButton(icon=ft.Icons.REFRESH, icon_color=c["heading"], on_click=app.task(load))],
    )
