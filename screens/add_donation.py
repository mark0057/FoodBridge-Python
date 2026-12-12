import flet as ft

import services
from ui import button, card, field, screen, txt


def build(app):
    c = app.c
    user = app.user or {}

    food_name = field("Food item(s)", c, hint="e.g. Veg biryani, dal, rotis")
    food_type = ft.Dropdown(
        label="Food type",
        value="Veg",
        options=[ft.DropdownOption(key=k, text=k) for k in ["Veg", "Non-veg", "Veg & Non-veg", "Bakery / Packaged"]],
        border_radius=12,
    )
    quantity = field("Quantity (number of servings)", c, keyboard=ft.KeyboardType.NUMBER)
    prepared_at = field("Prepared at", c, hint="e.g. Today 7:00 PM")
    best_before = field("Best before", c, hint="e.g. Today 11:00 PM")
    storage_info = field("Storage information", c, hint="e.g. Kept hot in sealed containers")
    pickup_address = field("Pickup address", c, value=user.get("address") or "")
    contact_phone = field("Contact phone", c, value=user.get("phone") or "", keyboard=ft.KeyboardType.PHONE)
    notes = field("Notes (optional)", c, multiline=True)
    submit = button("Submit Donation", None, c)

    async def save():
        required = [food_name, quantity, prepared_at, best_before, pickup_address, contact_phone]
        if any(not (f.value or "").strip() for f in required):
            app.alert("Missing Details", "Please fill in all fields except notes.")
            return
        try:
            servings = int(quantity.value)
            if servings <= 0:
                raise ValueError
        except ValueError:
            app.alert("Invalid Quantity", "Quantity must be a whole number greater than 0.")
            return
        
        phone = contact_phone.value.strip().replace(" ", "")
        if not (phone.isdigit() and len(phone) == 10):
            app.alert("Invalid Phone", "Please enter a 10-digit contact phone number.")
            return
            
        if len(food_name.value.strip()) > 100:
            app.alert("Name Too Long", "Food item name must be 100 characters or fewer.")
            return

        data = {
            "food_name": food_name.value.strip(),
            "food_type": food_type.value,
            "quantity": servings,
            "prepared_at": prepared_at.value.strip(),
            "best_before": best_before.value.strip(),
            "storage_info": (storage_info.value or "").strip() or None,
            "pickup_address": pickup_address.value.strip(),
            "contact_phone": contact_phone.value.strip(),
            "notes": (notes.value or "").strip() or None,
            "status": "pending",
        }

        submit.disabled = True
        submit.content.value = "Submitting…"
        app.page.update()
        try:
            await app.call(services.create_donation, user["id"], data)
        except Exception as error:
            app.alert("Donation Failed", services.error_text(error))
            return
        finally:
            submit.disabled = False
            submit.content.value = "Submit Donation"
            app.page.update()

        app.go("dashboard")
        app.alert("Success!", "Your food donation has been submitted.")

    submit.on_click = app.task(save)

    return screen(
        app,
        "Add Donation",
        [
            card(
                txt("🛡️ Only donate food that is fresh, safely stored and fit to eat.", 13, c["muted"]),
                c,
                bgcolor=c["soft"],
            ),
            food_name,
            food_type,
            quantity,
            prepared_at,
            best_before,
            storage_info,
            pickup_address,
            contact_phone,
            notes,
            submit,
        ],
        on_back=lambda: app.go("dashboard"),
    )
