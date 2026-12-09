"""Small reusable UI building blocks shared by every screen."""

import flet as ft

from theme import STATUS_COLORS, STATUS_LABELS

BOLD = ft.FontWeight.BOLD
CENTER = ft.CrossAxisAlignment.CENTER


def txt(value, size=14, color=None, bold=False, align=None, italic=False):
    return ft.Text(
        str(value),
        size=size,
        color=color,
        weight=BOLD if bold else None,
        text_align=align,
        italic=italic,
    )


def card(content, c, padding=16, bgcolor=None, on_click=None, radius=16):
    return ft.Container(
        content=content,
        bgcolor=bgcolor or c["card"],
        border_radius=radius,
        padding=padding,
        on_click=on_click,
        ink=on_click is not None,
    )


def button(label, on_click, c, bgcolor=None, color=None, disabled=False, outlined=False):
    """Full-width rounded button (looks like the Pressable buttons in the RN app)."""
    bg = None if outlined else (bgcolor or c["accent"])
    fg = color or (c["accent"] if outlined else "#FFFFFF")
    return ft.Container(
        content=ft.Text(label, size=16, weight=BOLD, color=fg),
        bgcolor=bg,
        border=ft.Border.all(1.5, c["accent"]) if outlined else None,
        border_radius=14,
        padding=ft.Padding(left=16, top=15, right=16, bottom=15),
        alignment=ft.Alignment.CENTER,
        on_click=None if disabled else on_click,
        opacity=0.6 if disabled else 1,
        ink=True,
    )


def small_button(label, on_click, color):
    return ft.Container(
        content=ft.Text(label, size=13, weight=BOLD, color="#FFFFFF"),
        bgcolor=color,
        border_radius=10,
        padding=ft.Padding(left=14, top=9, right=14, bottom=9),
        on_click=on_click,
        ink=True,
    )


def field(label, c, value="", password=False, multiline=False, keyboard=None, hint=None):
    return ft.TextField(
        label=label,
        value=value or "",
        hint_text=hint,
        password=password,
        can_reveal_password=password,
        multiline=multiline,
        min_lines=3 if multiline else None,
        keyboard_type=keyboard,
        border_radius=12,
        bgcolor=c["card"],
        color=c["text"],
        border_color=c["border"],
        focused_border_color=c["accent"],
    )


def header(app, title, on_back=None, trailing=None):
    c = app.c
    left = []
    if on_back:
        left.append(
            ft.Container(
                content=ft.Text("←", size=24, weight=BOLD, color=c["heading"]),
                on_click=lambda e: on_back(),
                padding=ft.Padding(left=0, top=0, right=12, bottom=0),
            )
        )
    left.append(ft.Text(title, size=22, weight=BOLD, color=c["heading"], expand=True))
    return ft.Row(left + (trailing or []), vertical_alignment=CENTER)


def screen(app, title, controls, on_back=None, trailing=None):
    """Header + scrollable body, used by almost every screen."""
    return ft.Column(
        [
            header(app, title, on_back, trailing),
            ft.Column(controls, spacing=12, scroll=ft.ScrollMode.AUTO, expand=True),
        ],
        spacing=16,
        expand=True,
    )


def theme_toggle(app):
    icon = "☀️" if app.theme_name == "dark" else "🌙"
    return ft.Container(
        content=ft.Text(icon, size=20),
        on_click=lambda e: app.page.run_task(app.toggle_theme),
        padding=6,
        tooltip="Switch theme",
    )


def status_chip(status):
    color = STATUS_COLORS.get(status, "#888888")
    return ft.Container(
        content=ft.Text(STATUS_LABELS.get(status, status or "-"), size=11, weight=BOLD, color="#FFFFFF"),
        bgcolor=color,
        border_radius=20,
        padding=ft.Padding(left=10, top=4, right=10, bottom=4),
    )


def info_line(label, value, c):
    if not value:
        return ft.Container()
    return ft.Row(
        [
            ft.Text(f"{label}:", size=13, weight=BOLD, color=c["muted"]),
            ft.Text(str(value), size=13, color=c["text"], expand=True),
        ],
        vertical_alignment=ft.CrossAxisAlignment.START,
    )


def empty_state(message, c):
    return ft.Container(
        content=txt(message, 14, c["muted"], align=ft.TextAlign.CENTER),
        padding=30,
        alignment=ft.Alignment.CENTER,
    )


def loading(c):
    return ft.Container(
        content=ft.ProgressRing(width=28, height=28, color=c["accent"]),
        alignment=ft.Alignment.CENTER,
        padding=30,
    )


def nav_menu(app, items):
    """☰ menu in the top-right corner. items = [(label, callback), ...]"""
    return ft.PopupMenuButton(
        icon=ft.Icons.MENU,
        icon_color=app.c["heading"],
        items=[ft.PopupMenuItem(content=ft.Text(label), on_click=lambda e, cb=cb: cb()) for label, cb in items],
    )


def role_menu(app):
    """Menu items shared by the three dashboards."""
    return nav_menu(
        app,
        [
            ("👤  Profile", lambda: app.go("profile")),
            ("📊  Impact Analytics", lambda: app.go("impact_analytics")),
            ("🔔  Notifications", lambda: app.go("notifications")),
            ("❓  Help & FAQ", lambda: app.go("help_faq")),
            ("💬  Chatbot", lambda: app.go("chatbot")),
            ("🚪  Log out", lambda: app.page.run_task(app.logout)),
        ],
    )


def short_date(value):
    """'2026-12-09T10:15:00+00:00' -> '09 Dec 2026, 10:15'"""
    if not value:
        return ""
    from datetime import datetime

    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return dt.astimezone().strftime("%d %b %Y, %H:%M")
    except ValueError:
        return str(value)
