"""Password reset.

The Expo app opened this screen from a deep link in the reset email.
Desktop/mobile Python apps can't receive that link easily, so here the user
types the 6-digit code from the email instead (see README -> Supabase setup).
"""

import flet as ft

import services
from ui import button, card, field, screen, txt


def build(app, email=""):
    c = app.c
    email_field = field("Email", c, value=email, keyboard=ft.KeyboardType.EMAIL)
    code_field = field("6-digit code from the email", c, keyboard=ft.KeyboardType.NUMBER)
    new_password = field("New password", c, password=True)
    confirm = field("Confirm new password", c, password=True)
    submit = button("Update Password", None, c)

    async def resend():
        if not (email_field.value or "").strip():
            app.alert("Email Required", "Please enter your email first.")
            return
        try:
            await app.call(services.send_password_reset, email_field.value)
            app.alert("Code Sent", "Check your email for a new reset code.")
        except Exception as error:
            app.alert("Reset Failed", services.error_text(error))

    async def update():
        if not (code_field.value or "").strip():
            app.alert("Code Required", "Enter the code from your email.")
            return
        if len(new_password.value or "") < 6:
            app.alert("Weak Password", "Password must be at least 6 characters.")
            return
        if new_password.value != confirm.value:
            app.alert("Password Mismatch", "The two passwords do not match.")
            return
        submit.disabled = True
        app.page.update()
        try:
            await app.call(services.verify_recovery_code, email_field.value, code_field.value)
            await app.call(services.update_password, new_password.value)
            await app.call(services.sign_out)
        except Exception as error:
            app.alert("Password Update Failed", services.error_text(error))
            return
        finally:
            submit.disabled = False
            app.page.update()
        await app.clear_session()
        app.go("login", email=email_field.value)
        app.alert("Success", "Your password has been updated successfully. Please log in.")

    submit.on_click = app.task(update)

    return screen(
        app,
        "Reset password",
        [
            card(txt("Enter the code we emailed you and choose a new password.", 14, c["muted"]), c, bgcolor=c["soft"]),
            email_field,
            code_field,
            new_password,
            confirm,
            submit,
            ft.TextButton("Send a new code", on_click=app.task(resend)),
        ],
        on_back=lambda: app.go("login"),
    )
