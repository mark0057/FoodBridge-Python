import flet as ft

import services
from ui import button, field, screen, txt


def build(app, email=""):
    c = app.c
    email_field = field("Email", c, value=email, keyboard=ft.KeyboardType.EMAIL)
    password_field = field("Password", c, password=True)
    submit = button("Log In", None, c)

    async def login():
        if not (email_field.value or "").strip() or not password_field.value:
            app.alert("Missing Details", "Please enter your email and password.")
            return
        submit.disabled = True
        submit.content.value = "Logging in…"
        app.page.update()
        try:
            response = await app.call(services.sign_in, email_field.value, password_field.value)
        except Exception as error:
            submit.disabled = False
            submit.content.value = "Log In"
            app.page.update()
            app.alert("Login Failed", services.error_text(error))
            return
        await app.login_done(response)

    async def forgot_password():
        address = (email_field.value or "").strip()
        if not address:
            app.alert("Email Required", "Please enter your registered email address first.")
            return
        try:
            await app.call(services.send_password_reset, address)
        except Exception as error:
            app.alert("Reset Failed", services.error_text(error))
            return
        app.go("reset_password", email=address)
        app.alert("Check Your Email", "We sent a password reset code to your email. Enter it below.")

    submit.on_click = app.task(login)
    password_field.on_submit = app.task(login)

    return screen(
        app,
        "Welcome back",
        [
            txt("Log in to continue rescuing food. 🌿", 14, c["muted"]),
            email_field,
            password_field,
            ft.Row(
                [ft.TextButton("Forgot password?", on_click=app.task(forgot_password))],
                alignment=ft.MainAxisAlignment.END,
            ),
            submit,
            ft.TextButton("New here? Create an account", on_click=lambda e: app.go("account_type")),
        ],
        on_back=lambda: app.go("home"),
    )
