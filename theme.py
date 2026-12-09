"""Colour palettes for the light and dark themes."""

LIGHT = {
    "bg": "#F5F0E5",
    "card": "#FFFFFF",
    "soft": "#E5EDE3",
    "brand": "#123D2B",        # dark green panels (hero card, logo box)
    "brand_soft": "#1D503A",
    "heading": "#123D2B",
    "text": "#24352A",
    "muted": "#68776B",
    "subtle": "#829083",
    "accent": "#E98B45",
    "accent_light": "#F3AD70",
    "hero_text": "#DCE8DF",
    "border": "#D9D3C4",
    "danger": "#C0392B",
    "success": "#2E7D4F",
    "on_brand": "#FFFFFF",
}

DARK = {
    "bg": "#0E1712",
    "card": "#18251D",
    "soft": "#1F3127",
    "brand": "#1D503A",
    "brand_soft": "#26634A",
    "heading": "#E6EFE8",
    "text": "#D5E0D8",
    "muted": "#A9B8AD",
    "subtle": "#7E8E83",
    "accent": "#E98B45",
    "accent_light": "#F3AD70",
    "hero_text": "#DCE8DF",
    "border": "#2C3F33",
    "danger": "#E57368",
    "success": "#5DBB85",
    "on_brand": "#FFFFFF",
}

STATUS_COLORS = {
    "pending": "#C98A1B",
    "accepted": "#2F6FB5",
    "rejected": "#C0392B",
    "assigned": "#7A4FB5",
    "picked_up": "#1F8A8A",
    "delivered": "#2E7D4F",
}

STATUS_LABELS = {
    "pending": "Pending",
    "accepted": "Accepted",
    "rejected": "Rejected",
    "assigned": "Volunteer assigned",
    "picked_up": "Picked up",
    "delivered": "Delivered",
}


def palette(theme_name: str) -> dict:
    return DARK if theme_name == "dark" else LIGHT
