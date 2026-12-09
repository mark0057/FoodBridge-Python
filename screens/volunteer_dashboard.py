"""Volunteer dashboard: see assigned pickups and update collection status."""

import flet as ft

import services
from screens.my_donations import donation_card
from ui import CENTER, card, empty_state, info_line, loading, role_menu, small_button, theme_toggle, txt


def build(app):
    c = app.c
    user = app.user or {}
    active = ft.Column([loading(c)], spacing=12)
    done = ft.Column(spacing=12)
    count_text = txt("", 13, c["muted"])

    async def update_status(d, status):
        try:
            await app.call(services.update_donation, d["id"], {"status": status})
        except Exception as error:
            app.alert("Update Failed", services.error_text(error))
            return
        await load()
        if status == "delivered":
            app.alert("Thank you! 🎉", "Delivery recorded. You just helped feed people.")

    def task_actions(d, people):
        donor = people.get(d.get("donor_id"), {})
        status = d.get("status")
        buttons = []
        if status == "assigned":
            buttons.append(small_button("Mark picked up", app.task(update_status, d, "picked_up"), c["accent"]))
        elif status == "picked_up":
            buttons.append(small_button("Mark delivered", app.task(update_status, d, "delivered"), c["success"]))
        return ft.Column(
            [
                info_line("Donor", donor.get("name"), c),
                info_line("Donor phone", d.get("contact_phone") or donor.get("phone"), c),
                info_line("Storage", d.get("storage_info"), c),
                ft.Row(buttons, spacing=8),
            ],
            spacing=6,
        )

    async def load():
        try:
            rows = await app.call(services.volunteer_donations, user["id"])
            people = await app.call(services.profiles_by_ids, [r.get("donor_id") for r in rows] + [r.get("ngo_id") for r in rows])
        except Exception as error:
            active.controls = [empty_state(f"Could not load pickups.\n{services.error_text(error)}", c)]
            app.page.update()
            return
        current = [r for r in rows if r.get("status") in ("assigned", "picked_up")]
        finished = [r for r in rows if r.get("status") == "delivered"]
        count_text.value = f"{len(current)} active · {len(finished)} delivered"
        active.controls = (
            [donation_card(d, c, people, task_actions(d, people)) for d in current]
            if current
            else [empty_state("No pickups assigned right now. NGOs will assign you soon! 🚴", c)]
        )
        done.controls = [donation_card(d, c, people) for d in finished[:10]]
        app.page.update()

    app.on_ready(load)

    return ft.Column(
        [
            ft.Row(
                [
                    ft.Column([txt("Volunteer Dashboard", 22, c["heading"], bold=True), count_text], spacing=0, expand=True),
                    ft.IconButton(icon=ft.Icons.REFRESH, icon_color=c["heading"], on_click=app.task(load)),
                    theme_toggle(app),
                    role_menu(app),
                ],
                vertical_alignment=CENTER,
            ),
            ft.Column(
                [
                    card(
                        txt(f"Hi {(user.get('name') or '').split(' ')[0]}! Thanks for helping food reach people. 💚", 14, "#FFFFFF"),
                        c,
                        bgcolor=c["brand"],
                    ),
                    txt("My pickups", 18, c["heading"], bold=True),
                    active,
                    txt("Recently delivered", 18, c["heading"], bold=True),
                    done,
                ],
                spacing=12,
                scroll=ft.ScrollMode.AUTO,
                expand=True,
            ),
        ],
        spacing=14,
        expand=True,
    )
