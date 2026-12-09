"""NGO Partner dashboard: view, accept/reject donations and assign volunteers."""

import flet as ft

import services
from screens.my_donations import donation_card
from ui import BOLD, CENTER, empty_state, loading, role_menu, small_button, theme_toggle, txt

TABS = [
    ("available", "Available"),
    ("accepted", "Accepted"),
    ("in_progress", "In progress"),
    ("completed", "Completed"),
]


def build(app):
    c = app.c
    user = app.user or {}
    state = {"tab": "available", "available": [], "mine": [], "people": {}}

    tab_row = ft.Row(spacing=8, scroll=ft.ScrollMode.AUTO)
    body = ft.Column([loading(c)], spacing=12)

    def rows_for_tab():
        mine = state["mine"]
        tab = state["tab"]
        if tab == "available":
            # donations that asked for this NGO come first
            return sorted(state["available"], key=lambda d: d.get("preferred_ngo_id") != user["id"])
        if tab == "accepted":
            return [d for d in mine if d.get("status") == "accepted"]
        if tab == "in_progress":
            return [d for d in mine if d.get("status") in ("assigned", "picked_up")]
        return [d for d in mine if d.get("status") in ("delivered", "rejected")]

    def actions_for(d):
        status = d.get("status")
        buttons = []
        if status == "pending":
            buttons = [
                small_button("Accept", app.task(set_status, d, "accepted"), c["success"]),
                small_button("Reject", lambda e: confirm_reject(d), c["danger"]),
            ]
        elif status == "accepted":
            buttons = [small_button("Assign volunteer", app.task(open_assign, d), c["accent"])]
        elif status == "assigned":
            buttons = [small_button("Change volunteer", app.task(open_assign, d), c["muted"])]
        badge = []
        if d.get("preferred_ngo_id") == user["id"] and status == "pending":
            badge = [ft.Text("⭐ Donor requested you", size=12, weight=BOLD, color=c["accent"])]
        if not buttons and not badge:
            return None
        return ft.Column([*badge, ft.Row(buttons, spacing=8, wrap=True)], spacing=6)

    def draw_tabs():
        tab_row.controls = [
            ft.Container(
                content=ft.Text(label, size=13, weight=BOLD, color="#FFFFFF" if key == state["tab"] else c["heading"]),
                bgcolor=c["brand"] if key == state["tab"] else c["card"],
                border_radius=20,
                padding=ft.Padding(left=14, top=8, right=14, bottom=8),
                on_click=lambda e, k=key: switch(k),
            )
            for key, label in TABS
        ]

    def draw():
        draw_tabs()
        rows = rows_for_tab()
        if not rows:
            body.controls = [empty_state("Nothing here right now.", c)]
        else:
            body.controls = [donation_card(d, c, state["people"], actions_for(d)) for d in rows]
        app.page.update()

    def switch(tab):
        state["tab"] = tab
        draw()

    async def load():
        try:
            state["available"] = await app.call(services.pending_donations)
            state["mine"] = await app.call(services.ngo_donations, user["id"])
            ids = [d.get("volunteer_id") for d in state["mine"]] + [d.get("donor_id") for d in state["available"] + state["mine"]]
            state["people"] = await app.call(services.profiles_by_ids, ids)
        except Exception as error:
            body.controls = [empty_state(f"Could not load donations.\n{services.error_text(error)}", c)]
            app.page.update()
            return
        draw()

    async def set_status(d, status, extra=None):
        fields = {"status": status, "ngo_id": user["id"], **(extra or {})}
        try:
            await app.call(services.update_donation, d["id"], fields)
        except Exception as error:
            app.alert("Update Failed", services.error_text(error))
            return
        await load()

    def confirm_reject(d):
        app.confirm(
            "Reject donation?",
            f"Reject “{d.get('food_name')}”? It will be removed from the available list.",
            lambda: app.page.run_task(set_status, d, "rejected"),
            yes_label="Reject",
        )

    async def open_assign(d):
        try:
            volunteers = await app.call(services.list_volunteers)
        except Exception as error:
            app.alert("Error", services.error_text(error))
            return
        if not volunteers:
            app.alert("No Volunteers", "No volunteers have registered yet.")
            return

        picker = ft.Dropdown(
            label="Volunteer",
            value=d.get("volunteer_id"),
            options=[
                ft.DropdownOption(key=v["id"], text=f"{v.get('name') or 'Volunteer'} · {v.get('availability') or v.get('address') or ''}")
                for v in volunteers
            ],
        )
        pickup_time = ft.TextField(label="Pickup time", value=d.get("pickup_time") or "", hint_text="e.g. Today 8:30 PM")

        async def save():
            if not picker.value or not (pickup_time.value or "").strip():
                app.alert("Missing Details", "Choose a volunteer and enter a pickup time.")
                return
            app.page.pop_dialog()
            await set_status(d, "assigned", {"volunteer_id": picker.value, "pickup_time": pickup_time.value.strip()})

        app.page.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Assign volunteer"),
                content=ft.Column([txt(d.get("food_name"), 14, bold=True), picker, pickup_time], tight=True, spacing=12),
                actions=[
                    ft.TextButton("Cancel", on_click=lambda e: app.page.pop_dialog()),
                    ft.TextButton("Assign", on_click=app.task(save)),
                ],
            )
        )

    app.on_ready(load)
    draw_tabs()

    return ft.Column(
        [
            ft.Row(
                [
                    ft.Column(
                        [txt("NGO Dashboard", 22, c["heading"], bold=True), txt(user.get("name") or "", 13, c["muted"])],
                        spacing=0,
                        expand=True,
                    ),
                    ft.IconButton(icon=ft.Icons.REFRESH, icon_color=c["heading"], on_click=app.task(load)),
                    theme_toggle(app),
                    role_menu(app),
                ],
                vertical_alignment=CENTER,
            ),
            tab_row,
            ft.Column([body], scroll=ft.ScrollMode.AUTO, expand=True),
        ],
        spacing=14,
        expand=True,
    )
