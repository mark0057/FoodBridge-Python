# FoodBridge

### Good food deserves a second chance.

## Project Overview

FoodBridge is a mobile application designed to reduce food waste by connecting food donors, NGO partners, and volunteers. It helps surplus food reach people and communities who need it.

This version of FoodBridge is written entirely in **Python** using **Flet** (a Python framework for mobile and desktop apps) with **Supabase** as the backend.

## Objectives

- Reduce food wastage.
- Connect food donors with NGOs.
- Coordinate food collection and delivery.
- Encourage community participation.
- Track food donations and their impact.

## Key Features

- User registration, login, email verification and password reset.
- Role-based access for Food Donors, NGO Partners, and Volunteers.
- Food donation creation and tracking.
- NGO donation acceptance and rejection.
- Volunteer assignment and pickup scheduling.
- Volunteer pickup and delivery status updates.
- User profiles with profile photos.
- Impact analytics.
- Notifications and FAQ section.
- Smart NGO Matching.
- In-app chatbot with saved conversation history.
- Light and dark theme support.

## Technologies Used

- Python 3.10+
- Flet (UI for Android, iOS, macOS, Windows and web)
- Supabase (PostgreSQL database, Storage)
- Supabase Authentication
- supabase-py and python-dotenv

## Project Structure

```
FoodBridge/
├── main.py              # app entry point: navigation, theme, login session
├── supabase_client.py   # creates the Supabase client from .env
├── services.py          # every database / auth call
├── theme.py             # light and dark colours, status labels
├── ui.py                # shared widgets (cards, buttons, text fields…)
├── screens/             # one file per screen
│   ├── home.py                 account_type.py      registration.py
│   ├── login.py                reset_password.py    dashboard.py
│   ├── add_donation.py         my_donations.py      smart_ngo.py
│   ├── ngo_dashboard.py        volunteer_dashboard.py
│   ├── profile.py              edit_profile.py      impact_analytics.py
│   ├── notifications.py        help_faq.py          chatbot.py
│   └── splash.py
├── schema.sql           # database tables, security rules and functions
├── requirements.txt
├── pyproject.toml       # used by `flet build`
├── .env.example
└── docs/                # project overview, features, testing, team
```

## Requirements

- Python 3.10 or newer
- Visual Studio Code (or any editor)
- A Supabase project
- The **Flet** app on your phone (Play Store / App Store) to test on a real device

## Installation and Setup

1. Clone the repository and open the folder in VS Code.
2. Create a virtual environment and install dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and add your Supabase URL and anon key.
4. Set up Supabase (once):
   - Open **SQL Editor**, paste the contents of `schema.sql` and click **Run**.
   - Open **Authentication → Email Templates → Reset Password** and add this line to the email body so users receive a code:
     `Your FoodBridge reset code is: {{ .Token }}`
5. Run the app:

   ```bash
   flet run main.py            # opens a phone-sized window on your computer
   flet run --android main.py  # shows a QR code: scan it with the Flet app on your phone
   ```

## Troubleshooting Guide

| Problem | Possible Solution |
|---|---|
| Supabase URL is missing | Check that the `.env` file contains the correct Supabase URL. |
| Supabase authentication fails | Verify your Supabase credentials and authentication settings. |
| Dependencies are missing | Run `pip install -r requirements.txt`. |
| Application fails to start | Check terminal output for errors and verify project configuration. |
| Database connection fails | Verify your Supabase URL, API key and internet connection. |
| Git changes are not appearing | Run `git status` and ensure the correct branch is selected. |
## Building an Android app

```bash
flet build apk
```

The APK is created in `build/apk/`.

## Security

- `.env` is listed in `.gitignore` and must never be committed.
- Only the Supabase **anon** key is used in the app. Row Level Security in `schema.sql` controls who can read or change each donation.

## License

See `LICENSE`.
