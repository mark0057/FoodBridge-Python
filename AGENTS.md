This is a Python mobile application built with Flet and Supabase. Prioritize mobile-first layouts, simple readable code, and cross-platform compatibility (Android, iOS, desktop).

## Flet changes often — check the docs

Flet 1.0 removed many older APIs (`ft.app` → `ft.run`, `ElevatedButton` → `Button`, `page.open` → `page.show_dialog`, `page.client_storage` → `ft.SharedPreferences()`). Before using a Flet API, check https://flet.dev/docs and the breaking-changes guide: https://flet.dev/docs/updates/breaking-changes/

## Commands

```bash
pip install -r requirements.txt   # install dependencies
flet run main.py                  # run on the computer
flet run --android main.py        # run on a phone with the Flet app
flet build apk                    # build an Android APK
python -m compileall -q .         # quick syntax check
```

Run the syntax check and try the app before declaring any task done.

## Structure & rules

- `main.py` holds the `FoodBridgeApp` class: navigation (`app.go("screen_name")`), theme, and login session.
- Every screen lives in `screens/` as a `build(app, **params)` function and is registered in `screens/__init__.py`.
- All Supabase calls go in `services.py`. Screens call them with `await app.call(services.fn, ...)` so the UI never freezes.
- Shared widgets live in `ui.py`; colours live in `theme.py`.
- Database changes go in `schema.sql` (keep it safe to re-run).
- Never commit `.env` or a Supabase service-role key.
