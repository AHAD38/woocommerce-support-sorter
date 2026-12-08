import os
from pathlib import Path

import requests
from dotenv import load_dotenv

# =====================================================
# GOOGLE SHEETS CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

WEB_APP_URL = os.getenv("GOOGLE_SHEETS_WEB_APP_URL", "").strip()

API_TOKEN = os.getenv("GOOGLE_SHEETS_API_TOKEN", "").strip()

TIMEOUT = 30


# =====================================================
# FETCH SHEET RECORDS
# =====================================================


def get_sheet_rows(sheet_name, limit=5000):

    if not WEB_APP_URL:
        raise ValueError("Google Sheets Web App URL is missing.")

    if not API_TOKEN:
        raise ValueError("Google Sheets API token is missing.")

    payload = {
        "token": API_TOKEN,
        "action": "get_rows",
        "sheet_name": sheet_name,
        "limit": limit,
    }

    response = requests.post(WEB_APP_URL, json=payload, timeout=TIMEOUT)

    response.raise_for_status()

    try:
        data = response.json()
    except ValueError as error:
        raise RuntimeError("Google Sheets returned an invalid response.") from error

    if not data.get("success"):
        raise RuntimeError(data.get("error", "Unable to retrieve records."))

    return data.get("rows", [])


# =====================================================
# FETCH SUPPORT TICKETS
# =====================================================


def get_tickets(limit=5000):

    return get_sheet_rows(sheet_name="Tickets", limit=limit)
