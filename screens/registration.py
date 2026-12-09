import flet as ft

import services
from ui import button, field, screen, txt

TITLES = {"donor": "Food Donor", "ngo": "NGO Partner", "volunteer": "Volunteer"}


def build(app):
    c = app.c
    role = app.selected_role or "donor"

    name_label = {"donor": "Business / your name", "ngo": "Organisation name", "volunteer": "Full name"}[role]
    name = field(name_label, c)
    email = field("Email", c, keyboard=ft.KeyboardType.EMAIL)
    phone = field("Phone number", c, keyboard=ft.KeyboardType.PHONE)
    address = field("Address / area", c)
    business_type = ft.Dropdown(
        label="Business type",
        options=[ft.DropdownOption(key=k, text=k) for k in ["Restaurant", "Hotel", "Caterer", "Event organiser", "Bakery", "Other"]],
        border_radius=12,
    )
    registration_number = field("NGO registration number", c)
    contact_name = field("Contact person", c)
    availability = field("Availability (e.g. weekday evenings)", c)
    password = field("Password (min 6 characters)", c, password=True)
    confirm = field("Confirm password", c, password=True)

    role_fields = {
        "donor": [business_type],
        "ngo": [registration_number, contact_name],
        "volunteer": [availability],
    }[role]

    submit = button("Create Account", None, c)

    async def register():
        values = {
            "name": (name.value or "").strip(),
            "email": (email.value or "").strip(),
            "phone": (phone.value or "").strip(),
            "address": (address.value or "").strip(),
        }
        if not all(values.values()):
            app.alert("Missing Details", "Please fill in name, email, phone and address.")
            return
        if "@" not in values["email"]:
            app.alert("Invalid Email", "Please enter a valid email address.")
            return
        if len(password.value or "") < 6:
            app.alert("Weak Password", "Password must be at least 6 characters.")
            return
        if password.value != confirm.value:
            app.alert("Password Mismatch", "The two passwords do not match.")
            return
        if role == "ngo" and not (registration_number.value or "").strip():
            app.alert("Missing Details", "Please enter your NGO registration number.")
            return

        metadata = {
            "role": role,
            "name": values["name"],
            "business_type": business_type.value or None,
            "registration_number": (registration_number.value or "").strip() or None,
            "contact_name": (contact_name.value or "").strip() or None,
            "phone": values["phone"],
            "address": values["address"],
            "availability": (availability.value or "").strip() or None,
        }

        submit.disabled = True
        submit.content.value = "Creating account…"
        app.page.update()
        try:
            response = await app.call(services.sign_up, values["email"], password.value, metadata)
        except Exception as error:
            app.alert("Registration Failed", services.error_text(error))
            return
        finally:
            submit.disabled = False
            submit.content.value = "Create Account"
            app.page.update()

        if response.session:
            await app.login_done(response)
            app.alert("Account Created", "Your FoodBridge account has been created successfully!")
        else:
            app.go("login", email=values["email"])
            app.alert("Check Your Email", "Please check your email to confirm your address, then log in.")

    submit.on_click = app.task(register)

    return screen(
        app,
        f"Join as {TITLES[role]}",
        [
            txt("Create your FoodBridge account.", 14, c["muted"]),
            name,
            *role_fields,
            email,
            phone,
            address,
            password,
            confirm,
            submit,
            ft.TextButton("Already have an account? Log in", on_click=lambda e: app.go("login")),
        ],
        on_back=lambda: app.go(app.registration_back),
    )
