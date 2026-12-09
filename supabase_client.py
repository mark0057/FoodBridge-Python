"""Creates the shared Supabase client (Python version of supabase.js).

The URL and anon key are read from a `.env` file next to this file:

    SUPABASE_URL=https://your-project.supabase.co
    SUPABASE_KEY=your-anon-public-key

Never put the service-role key here.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv(Path(__file__).with_name(".env"))

SUPABASE_URL = os.getenv("SUPABASE_URL") or os.getenv("EXPO_PUBLIC_SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY") or os.getenv("EXPO_PUBLIC_SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError(
        "Supabase is not configured. Copy .env.example to .env and fill in "
        "SUPABASE_URL and SUPABASE_KEY."
    )

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
