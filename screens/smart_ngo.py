"""Smart NGO Matching.

Ranks NGO partners for a donation using three simple factors:
  * Location  (50 pts) – shared words between the pickup address and the NGO's address
  * Capacity  (30 pts) – NGOs with fewer active pickups score higher
  * Experience (20 pts) – NGOs that completed more donations score higher
"""

import re

import flet as ft

import services
from ui import BOLD, CENTER, button, card, empty_state, info_line, loading, screen, small_button, txt

STOP_WORDS = {"the", "and", "road", "near", "street", "sector", "district", "india", "opp", "house", "no", "nagar", "colony"}


def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if len(w) > 2 and w not in STOP_WORDS}


def score_ngo(ngo, pickup_address):
    reasons = []
    shared = words(pickup_address) & words(ngo.get("address"))
    location = min(len(shared), 2) / 2 * 50
    if shared:
        reasons.append(f"📍 Near your pickup ({', '.join(sorted(shared)[:3])})")

    active = ngo.get("active_count") or 0
    capacity = (1 - min(active, 5) / 5) * 30
    reasons.append("🟢 Free to collect now" if active == 0 else f"🟡 {active} pickup(s) in progress")

    completed = ngo.get("completed_count") or 0
    experience = min(completed, 10) / 10 * 20
    if completed:
        reasons.append(f"✅ {completed} donation(s) completed")
    else:
        reasons.append("🆕 New partner")

    return round(location + capacity + experience), reasons


def build(app):
    c = app.c
    user = app.user or {}
    state = {"donations": [], "ngos": []}

    donation_picker = ft.Dropdown(label="Your pending donation", border_radius=12)
    results = ft.Column([loading(c)], spacing=12)

    def selected_donation():
        return next((d for d in state["donations"] if str(d["id"]) == str(donation_picker.value)), None)

    async def request_ngo(ngo):
        donation = selected_donation()
        if not donation:
            app.alert("Choose a Donation", "Pick one of your pending donations first.")
            return
        try:
            await app.call(services.update_donation, donation["id"], {"preferred_ngo_id": ngo["id"]})
        except Exception as error:
            app.alert("Request Failed", services.error_text(error))
            return
        app.alert("Request Sent", f"{ngo.get('name')} will see your donation marked as requested.")

    def show_matches(e=None):
        donation = selected_donation()
        pickup = donation["pickup_address"] if donation else user.get("address")
        if not state["ngos"]:
            results.controls = [empty_state("No NGO partners have registered yet.", c)]
            app.page.update()
            return
        ranked = sorted(((score_ngo(n, pickup), n) for n in state["ngos"]), key=lambda x: x[0][0], reverse=True)
        cards = []
        for position, ((score, reasons), ngo) in enumerate(ranked[:10], start=1):
            cards.append(
                card(
                    ft.Column(
                        [
                            ft.Row(
                                [
                                    txt(f"#{position}", 16, c["accent"], bold=True),
                                    ft.Text(ngo.get("name") or "NGO", size=16, weight=BOLD, color=c["heading"], expand=True),
                                    ft.Container(
                                        content=txt(f"{score}% match", 12, "#FFFFFF", bold=True),
                                        bgcolor=c["brand"],
                                        border_radius=20,
                                        padding=ft.Padding(left=10, top=4, right=10, bottom=4),
                                    ),
                                ],
                                vertical_alignment=CENTER,
                            ),
                            *[txt(r, 13, c["muted"]) for r in reasons],
                            info_line("Address", ngo.get("address"), c),
                            info_line("Phone", ngo.get("phone"), c),
                            small_button("Request this NGO", app.task(request_ngo, ngo), c["accent"]) if donation else ft.Container(),
                        ],
                        spacing=6,
                    ),
                    c,
                )
            )
        results.controls = cards
        app.page.update()

    async def load():
        try:
            mine = await app.call(services.donor_donations, user["id"])
            state["ngos"] = await app.call(services.ngo_directory)
        except Exception as error:
            results.controls = [empty_state(f"Could not load NGOs.\n{services.error_text(error)}", c)]
            app.page.update()
            return
        state["donations"] = [d for d in mine if d.get("status") == "pending"]
        donation_picker.options = [
            ft.DropdownOption(key=str(d["id"]), text=f"{d.get('food_name')} ({d.get('quantity')} servings)") for d in state["donations"]
        ]
        if state["donations"]:
            donation_picker.value = str(state["donations"][0]["id"])
        show_matches()

    app.on_ready(load)

    return screen(
        app,
        "Smart NGO Matching",
        [
            card(
                txt("We rank NGOs by distance to your pickup, how busy they are and their track record.", 13, c["muted"]),
                c,
                bgcolor=c["soft"],
            ),
            donation_picker,
            button("Find best matches", show_matches, c),
            results,
        ],
        on_back=lambda: app.go("dashboard"),
    )
