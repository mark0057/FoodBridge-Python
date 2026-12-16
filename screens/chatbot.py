"""FoodBridge Assistant: a rule-based chatbot with predefined answers.

Conversation history is stored in the `chat_messages` table so it is kept
between sessions, and the user can clear it.
"""

import flet as ft

import services
import re

from ui import BOLD, txt

WELCOME = "Hi! I'm the FoodBridge Assistant 🌿. Ask me about donating, NGOs, volunteering, food safety or your account."

# (keywords, answer). The first rule with a matching keyword wins.
RULES = [
    (["safe", "safety", "expire", "stale", "fresh", "storage"], "Only donate food that is fresh and stored safely. Hot food should stay hot, cold food cold, and always mention the best-before time so NGOs can plan pickup."),
    (["status", "track", "where is", "my donations"], "Open 📦 My Donations or 🔔 Notifications to see each donation's status: Pending → Accepted → Volunteer assigned → Picked up → Delivered."),
    (["match", "which ngo", "best ngo", "smart"], "Smart NGO Matching ranks NGOs by location, how busy they are and their track record. Open it from your donor dashboard."),
    (["accept", "reject"], "NGO partners can accept or reject donations from the Available tab on the NGO dashboard."),
    (["assign", "volunteer"], "NGOs assign a volunteer and pickup time from the Accepted tab. Volunteers then see the pickup on their dashboard."),
    (["pickup", "pick up", "deliver", "collected"], "Volunteers tap “Mark picked up” after collecting the food and “Mark delivered” after delivery. Everyone gets notified."),
    (["password", "forgot", "reset", "login", "log in"], "Forgot your password? On the login screen enter your email and tap “Forgot password?”. You'll get a code by email to set a new one."),
    (["profile", "photo", "name", "edit"], "Go to Profile → Edit Profile to change your name, phone, address or profile photo."),
    (["dark", "theme", "light", "mode"], "Tap 🌙 / ☀️ at the top of your dashboard to switch themes."),
    (["impact", "analytics", "stats", "meals"], "Impact Analytics shows meals rescued, donations completed and community members. Open it from the ☰ menu."),
    # General rules go last so specific questions are answered first.
    (["donate", "donation", "add food", "list food"], "To donate, open your dashboard and tap ➕ Add Donation. Add the food, quantity, when it was prepared, best-before time and pickup address."),
    (["contact", "help", "support"], "Check Help & FAQ in the ☰ menu. For a specific pickup, use the phone number shown on the donation card."),
    (["thank", "thanks"], "You're welcome! Every rescued meal matters. 💚"),
    (["hello", "hi", "hey", "namaste"], "Hello! 👋 How can I help you with FoodBridge today?"),
]
    
    


ROLE_TIPS = {
    "donor": "Tip: listing food early gives NGOs more time to arrange pickup.",
    "ngo": "Tip: check the ⭐ requested donations first – donors chose your NGO for them.",
    "volunteer": "Tip: call the donor before leaving so the food is ready when you arrive.",
}


def reply_for(message, role):
    text = message.lower()
    tokens = set(re.findall(r"[a-z]+", text))
    for keywords, answer in RULES:
        # short words must match a whole word ("hi" must not match "which")
        if any(k in tokens or (len(k) >= 4 and k in text) for k in keywords):
            return answer
    return (
        "Sorry, I didn't understand that. Try asking about donating, food safety, "
        "tracking a donation, NGOs, volunteers or your account. " + ROLE_TIPS.get(role, "")
    )


def build(app):
    c = app.c
    user = app.user or {}
    state = {"saving": True}

    messages = ft.ListView(spacing=10, expand=True, auto_scroll=True)
    entry = ft.TextField(
        hint_text="Type your question…",
        expand=True,
        border_radius=24,
        bgcolor=c["card"],
        color=c["text"],
        border_color=c["border"],
    )

    def bubble(sender, text):
        mine = sender == "user"
        return ft.Row(
            [
                ft.Container(
                    content=ft.Text(text, size=14, color="#FFFFFF" if mine else c["text"], selectable=True),
                    bgcolor=c["accent"] if mine else c["card"],
                    border_radius=16,
                    padding=12,
                    width=280,
                )
            ],
            alignment=ft.MainAxisAlignment.END if mine else ft.MainAxisAlignment.START,
        )

    async def store(sender, text):
        if not state["saving"]:
            return
        try:
            await app.call(services.save_chat_message, user["id"], sender, text)
        except Exception as error:
            state["saving"] = False
            print("Chat history not saved:", services.error_text(error))

    async def send(e=None):
        message = (entry.value or "").strip()
        if not message:
            return
        entry.value = ""
        answer = reply_for(message, user.get("role"))
        messages.controls.append(bubble("user", message))
        messages.controls.append(bubble("bot", answer))
        app.page.update()
        await store("user", message)
        await store("bot", answer)

    async def load_history():
        try:
            history = await app.call(services.chat_history, user["id"])
        except Exception as error:
            state["saving"] = False
            history = []
            print("Chat history unavailable:", services.error_text(error))
        messages.controls = [bubble("bot", WELCOME)] + [bubble(h["sender"], h["message"]) for h in history]
        app.page.update()

    async def clear_history():
        try:
            await app.call(services.clear_chat_history, user["id"])
        except Exception as error:
            app.alert("Could Not Clear", services.error_text(error))
            return
        messages.controls = [bubble("bot", WELCOME)]
        app.page.update()

    entry.on_submit = lambda e: app.page.run_task(send)
    app.on_ready(load_history)

    quick = ["How do I donate?", "Food safety", "Track my donation", "Reset password"]

    def ask(question):
        entry.value = question
        app.page.run_task(send)

    return ft.Column(
        [
            ft.Row(
                [
                    ft.Container(
                        content=ft.Text("←", size=24, weight=BOLD, color=c["heading"]),
                        on_click=lambda e: app.go_role_home(),
                        padding=ft.Padding(left=0, top=0, right=12, bottom=0),
                    ),
                    ft.Column([txt("FoodBridge Assistant", 20, c["heading"], bold=True), txt("Predefined answers · always online", 12, c["muted"])], spacing=0, expand=True),
                    ft.TextButton(
                        "Clear",
                        on_click=lambda e: app.confirm(
                            "Clear conversation?",
                            "This deletes your chat history.",
                            lambda: app.page.run_task(clear_history),
                            yes_label="Clear",
                        ),
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            ft.Container(content=messages, expand=True),
            ft.Row(
                [
                    ft.Container(
                        content=ft.Text(q, size=12, color=c["heading"]),
                        bgcolor=c["card"],
                        border_radius=20,
                        padding=ft.Padding(left=12, top=7, right=12, bottom=7),
                        on_click=lambda e, q=q: ask(q),
                    )
                    for q in quick
                ],
                scroll=ft.ScrollMode.AUTO,
                spacing=8,
            ),
            ft.Row(
                [entry, ft.IconButton(icon=ft.Icons.SEND, icon_color=c["accent"], on_click=lambda e: app.page.run_task(send))],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        ],
        spacing=10,
        expand=True,
    )
