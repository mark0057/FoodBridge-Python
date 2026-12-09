"""Every screen is a `build(app, **params)` function that returns a Flet control.

This table plays the same role as the chain of `if (currentScreen === ...)`
blocks in App.js.
"""

from screens import (
    account_type,
    add_donation,
    chatbot,
    dashboard,
    edit_profile,
    help_faq,
    home,
    impact_analytics,
    login,
    my_donations,
    ngo_dashboard,
    notifications,
    profile,
    registration,
    reset_password,
    smart_ngo,
    splash,
    volunteer_dashboard,
)

SCREENS = {
    "splash": splash.build,
    "home": home.build,
    "account_type": account_type.build,
    "registration": registration.build,
    "login": login.build,
    "reset_password": reset_password.build,
    "dashboard": dashboard.build,
    "add_donation": add_donation.build,
    "my_donations": my_donations.build,
    "ngo_dashboard": ngo_dashboard.build,
    "volunteer_dashboard": volunteer_dashboard.build,
    "profile": profile.build,
    "edit_profile": edit_profile.build,
    "impact_analytics": impact_analytics.build,
    "notifications": notifications.build,
    "help_faq": help_faq.build,
    "smart_ngo": smart_ngo.build,
    "chatbot": chatbot.build,
}
