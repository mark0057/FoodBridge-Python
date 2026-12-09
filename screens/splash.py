import flet as ft

from ui import loading, txt


def build(app):
    c = app.c
    return ft.Column(
        [txt("🌿", 48), txt("FoodBridge", 26, c["heading"], bold=True), loading(c)],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        alignment=ft.MainAxisAlignment.CENTER,
        expand=True,
    )
