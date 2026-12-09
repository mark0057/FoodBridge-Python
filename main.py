"""FoodBridge - Python version (Flet).

Python port of App.js. Like the original, one `current screen` value decides
what is shown, and the App object keeps the shared state: the logged-in user,
the theme and where each "Back" button should go.

Run on your computer:   flet run main.py
Run on your phone:      flet run --android   (or --ios), then scan the QR code
"""

import asyncio

import flet as ft

import services
from screens import SCREENS
from theme import palette

THEME_KEY = "foodbridge_theme"
SESSION_KEY = "foodbridge_session"


class FoodBridgeApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self.prefs = ft.SharedPreferences()

        # state (same as the useState hooks in App.js)
        self.current_screen = "home"
        self.params = {}
        self.theme_name = "light"
        self.user = None
        self.selected_role = None
        self.registration_back = "home"
        self._ready_tasks = []

    # ------------------------------------------------------------ helpers

    @property
    def c(self):
        """Colours for the current theme."""
        return palette(self.theme_name)

    async def call(self, fn, *args):
        """Run a blocking Supabase call on a background thread."""
        return await asyncio.to_thread(fn, *args)

    def task(self, coro_fn, *args):
        """Turn an async function into an on_click handler."""
        return lambda e: self.page.run_task(coro_fn, *args)

    def on_ready(self, coro_fn):
        """A screen asks to load its data once it is on screen."""
        self._ready_tasks.append(coro_fn)

    def alert(self, title, message):
        dialog = ft.AlertDialog(
            title=ft.Text(title),
            content=ft.Text(message),
            actions=[ft.TextButton("OK", on_click=lambda e: self.page.pop_dialog())],
        )
        self.page.show_dialog(dialog)

    def confirm(self, title, message, on_yes, yes_label="Yes"):
        def yes(e):
            self.page.pop_dialog()
            on_yes()

        dialog = ft.AlertDialog(
            title=ft.Text(title),
            content=ft.Text(message),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: self.page.pop_dialog()),
                ft.TextButton(yes_label, on_click=yes),
            ],
        )
        self.page.show_dialog(dialog)

    # ------------------------------------------------------------ navigation

    def go(self, screen_name, **params):
        self.current_screen = screen_name
        self.params = params
        self.render()

    def role_home(self):
        role = (self.user or {}).get("role")
        if role == "ngo":
            return "ngo_dashboard"
        if role == "volunteer":
            return "volunteer_dashboard"
        return "dashboard"

    def go_role_home(self):
        self.go(self.role_home())

    def render(self):
        self._ready_tasks = []
        build = SCREENS[self.current_screen]
        view = build(self, **self.params)

        self.page.bgcolor = self.c["bg"]
        self.page.theme_mode = ft.ThemeMode.DARK if self.theme_name == "dark" else ft.ThemeMode.LIGHT
        self.page.controls.clear()
        self.page.add(
            ft.SafeArea(
                content=ft.Container(content=view, padding=ft.Padding(left=20, top=16, right=20, bottom=12), expand=True),
                expand=True,
            )
        )
        self.page.update()

        for coro_fn in self._ready_tasks:
            self.page.run_task(coro_fn)

    # ------------------------------------------------------------ theme

    async def load_theme(self):
        try:
            saved = await self.prefs.get(THEME_KEY)
            if saved in ("light", "dark"):
                self.theme_name = saved
        except Exception as error:  # storage is a nice-to-have
            print("Theme loading error:", error)

    async def toggle_theme(self):
        self.theme_name = "dark" if self.theme_name == "light" else "light"
        self.render()
        try:
            await self.prefs.set(THEME_KEY, self.theme_name)
        except Exception as error:
            print("Theme saving error:", error)

    # ------------------------------------------------------------ user & session

    def set_user(self, auth_user):
        meta = auth_user.user_metadata or {}
        self.user = {
            "id": auth_user.id,
            "name": meta.get("name") or auth_user.email,
            "email": auth_user.email,
            "role": meta.get("role") or "donor",
            "avatar_path": meta.get("avatar_path"),
            "phone": meta.get("phone"),
            "address": meta.get("address"),
            "availability": meta.get("availability"),
        }

    async def save_session(self, session):
        if not session:
            return
        try:
            await self.prefs.set(SESSION_KEY, f"{session.access_token}|{session.refresh_token}")
        except Exception as error:
            print("Session saving error:", error)

    async def clear_session(self):
        try:
            await self.prefs.remove(SESSION_KEY)
        except Exception:
            pass

    async def restore_session(self):
        """Keep the user logged in between app launches (like AsyncStorage did)."""
        try:
            saved = await self.prefs.get(SESSION_KEY)
            if not saved or "|" not in saved:
                return False
            access_token, refresh_token = saved.split("|", 1)
            user = await self.call(services.restore_session, access_token, refresh_token)
            if not user:
                return False
            self.set_user(user)
            await self.save_session(await self.call(services.current_session))
            return True
        except Exception as error:
            print("Session restore failed:", error)
            await self.clear_session()
            return False

    def watch_auth(self):
        """Save new tokens whenever Supabase refreshes them in the background."""

        def on_change(event, session):
            if event in ("TOKEN_REFRESHED", "SIGNED_IN") and session:
                self.page.run_task(self.save_session, session)

        try:
            services.on_auth_change(on_change)
        except Exception as error:
            print("Auth listener error:", error)

    async def login_done(self, auth_response):
        self.set_user(auth_response.user)
        await self.save_session(auth_response.session)
        self.go_role_home()

    async def logout(self):
        try:
            await self.call(services.sign_out)
        except Exception as error:
            self.alert("Logout Failed", services.error_text(error))
            return
        await self.clear_session()
        self.user = None
        self.go("home")

    # ------------------------------------------------------------ start-up

    async def start(self):
        await self.load_theme()
        self.go("splash")
        self.watch_auth()
        if await self.restore_session():
            self.go_role_home()
        else:
            self.go("home")


def main(page: ft.Page):
    page.title = "FoodBridge"
    page.padding = 0
    page.window.width = 420   # phone-sized window when run on a computer
    page.window.height = 860
    app = FoodBridgeApp(page)
    page.run_task(app.start)


if __name__ == "__main__":
    ft.run(main)
