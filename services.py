"""All Supabase calls in one place.

These functions are normal (blocking) functions. Screens call them through
`await app.call(function, args...)`, which runs them on a background thread
so the UI never freezes while waiting for the network.
"""

import time

from supabase_client import supabase

AVATAR_BUCKET = "profile-photos"


def error_text(error) -> str:
    return getattr(error, "message", None) or str(error) or "Something went wrong."


# ---------------------------------------------------------------- auth

def sign_up(email, password, metadata):
    return supabase.auth.sign_up(
        {"email": email.strip(), "password": password, "options": {"data": metadata}}
    )


def sign_in(email, password):
    return supabase.auth.sign_in_with_password({"email": email.strip(), "password": password})


def sign_out():
    supabase.auth.sign_out()


def restore_session(access_token, refresh_token):
    """Log back in with tokens saved on the device. Returns the user or None."""
    response = supabase.auth.set_session(access_token, refresh_token)
    return response.user if response else None


def current_session():
    return supabase.auth.get_session()


def send_password_reset(email):
    supabase.auth.reset_password_for_email(email.strip())


def verify_recovery_code(email, code):
    return supabase.auth.verify_otp({"email": email.strip(), "token": code.strip(), "type": "recovery"})


def update_password(new_password):
    supabase.auth.update_user({"password": new_password})


def update_user_metadata(data):
    return supabase.auth.update_user({"data": data})


def on_auth_change(callback):
    return supabase.auth.on_auth_state_change(callback)


# ---------------------------------------------------------------- profiles

def update_profile_row(user_id, fields):
    supabase.table("profiles").update(fields).eq("id", user_id).execute()


def list_volunteers():
    return (
        supabase.table("profiles")
        .select("id, name, phone, address, availability")
        .eq("role", "volunteer")
        .order("name")
        .execute()
        .data
    )


def profiles_by_ids(ids):
    ids = [i for i in set(ids) if i]
    if not ids:
        return {}
    rows = supabase.table("profiles").select("id, name, phone, role").in_("id", ids).execute().data
    return {row["id"]: row for row in rows}


def upload_avatar(user_id, file_bytes, extension):
    extension = (extension or "jpg").lower().lstrip(".")
    path = f"{user_id}/avatar-{int(time.time())}.{extension}"
    content_type = "image/png" if extension == "png" else "image/jpeg"
    supabase.storage.from_(AVATAR_BUCKET).upload(
        path, file_bytes, {"content-type": content_type, "upsert": "true"}
    )
    return path


def avatar_url(path):
    if not path:
        return None
    return supabase.storage.from_(AVATAR_BUCKET).get_public_url(path)


# ---------------------------------------------------------------- donations

def create_donation(donor_id, data):
    return supabase.table("donations").insert({**data, "donor_id": donor_id}).execute().data


def donor_donations(donor_id):
    return (
        supabase.table("donations")
        .select("*")
        .eq("donor_id", donor_id)
        .order("created_at", desc=True)
        .execute()
        .data
    )


def pending_donations():
    return (
        supabase.table("donations")
        .select("*")
        .eq("status", "pending")
        .order("created_at", desc=True)
        .execute()
        .data
    )


def ngo_donations(ngo_id):
    return (
        supabase.table("donations")
        .select("*")
        .eq("ngo_id", ngo_id)
        .order("updated_at", desc=True)
        .execute()
        .data
    )


def volunteer_donations(volunteer_id):
    return (
        supabase.table("donations")
        .select("*")
        .eq("volunteer_id", volunteer_id)
        .order("updated_at", desc=True)
        .execute()
        .data
    )


def update_donation(donation_id, fields):
    return supabase.table("donations").update(fields).eq("id", donation_id).execute().data


def donations_for_user(user):
    """Every donation this user is involved in (used by notifications)."""
    role = user.get("role")
    if role == "ngo":
        return ngo_donations(user["id"]) + pending_donations()
    if role == "volunteer":
        return volunteer_donations(user["id"])
    return donor_donations(user["id"])


# ---------------------------------------------------------------- analytics & matching

def impact_stats():
    return supabase.rpc("impact_stats").execute().data or {}


def ngo_directory():
    return supabase.rpc("ngo_directory").execute().data or []


# ---------------------------------------------------------------- chatbot history

def chat_history(user_id):
    return (
        supabase.table("chat_messages")
        .select("sender, message, created_at")
        .eq("user_id", user_id)
        .order("created_at")
        .execute()
        .data
    )


def save_chat_message(user_id, sender, message):
    supabase.table("chat_messages").insert(
        {"user_id": user_id, "sender": sender, "message": message}
    ).execute()


def clear_chat_history(user_id):
    supabase.table("chat_messages").delete().eq("user_id", user_id).execute()
