import flet as ft

import services
from screens.profile import avatar
from ui import CENTER, button, field, screen, txt


def build(app):
    c = app.c
    user = app.user or {}
    state = {"avatar_path": None}

    name = field("Name", c, value=user.get("name"))
    phone = field("Phone", c, value=user.get("phone"), keyboard=ft.KeyboardType.PHONE)
    address = field("Address", c, value=user.get("address"))
    photo_status = txt("", 12, c["muted"])
    avatar_holder = ft.Container(content=avatar(app))
    save_button = button("Save Changes", None, c)

    async def pick_photo():
        try:
            files = await ft.FilePicker().pick_files(
                file_type=ft.FilePickerFileType.IMAGE, allow_multiple=False, with_data=True
            )
        except Exception as error:
            app.alert("Photo Error", services.error_text(error))
            return
        if not files:
            return
        chosen = files[0]
        data = chosen.bytes
        if data is None and chosen.path:
            with open(chosen.path, "rb") as f:
                data = f.read()
        if not data:
            app.alert("Photo Error", "Could not read that image.")
            return
        photo_status.value = "Uploading photo…"
        app.page.update()
        try:
            extension = chosen.name.rsplit(".", 1)[-1] if "." in chosen.name else "jpg"
            state["avatar_path"] = await app.call(services.upload_avatar, user["id"], data, extension)
        except Exception as error:
            photo_status.value = ""
            app.page.update()
            app.alert("Upload Failed", services.error_text(error))
            return
        app.user["avatar_path"] = state["avatar_path"]
        avatar_holder.content = avatar(app)
        photo_status.value = "Photo uploaded. Tap Save to keep it."
        app.page.update()

    async def save():
        new_name = (name.value or "").strip()
        if not new_name:
            app.alert("Name Required", "Please enter your name.")
            return
        updates = {"name": new_name, "phone": (phone.value or "").strip(), "address": (address.value or "").strip()}
        if state["avatar_path"]:
            updates["avatar_path"] = state["avatar_path"]
        save_button.disabled = True
        app.page.update()
        try:
            await app.call(services.update_user_metadata, updates)
            profile_fields = {k: v for k, v in updates.items() if k in ("name", "phone", "address")}
            await app.call(services.update_profile_row, user["id"], profile_fields)
        except Exception as error:
            app.alert("Update Failed", services.error_text(error))
            return
        finally:
            save_button.disabled = False
            app.page.update()
        app.user.update(updates)
        app.go("profile")
        app.alert("Success", "Your profile has been updated.")

    save_button.on_click = app.task(save)

    return screen(
        app,
        "Edit Profile",
        [
            ft.Column(
                [
                    avatar_holder,
                    ft.TextButton("📷 Change photo", on_click=app.task(pick_photo)),
                    photo_status,
                ],
                horizontal_alignment=CENTER,
                spacing=4,
            ),
            name,
            ft.TextField(label="Email (can't be changed)", value=user.get("email") or "", read_only=True, border_radius=12),
            phone,
            address,
            save_button,
        ],
        on_back=lambda: app.go("profile"),
    )
