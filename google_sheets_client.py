import os
from pathlib import Path

import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE, override=False)


def get_config(name):
    value = os.getenv(name)

    if value and str(value).strip():
        return str(value).strip()

    try:
        import streamlit as st

        value = st.secrets.get(name)
        if value and str(value).strip():
            return str(value).strip()
    except Exception:
        pass

    return None


class GoogleSheetsClient:

    def __init__(self):
        self.url = get_config("GOOGLE_SHEETS_WEB_APP_URL")
        self.token = get_config("GOOGLE_SHEETS_API_TOKEN")

        if not self.url:
            raise ValueError(
                "Google Sheets URL missing. Configure "
                "GOOGLE_SHEETS_WEB_APP_URL in .env or Streamlit Secrets."
            )

        if not self.token:
            raise ValueError(
                "Google Sheets API token missing. Configure "
                "GOOGLE_SHEETS_API_TOKEN in .env or Streamlit Secrets."
            )

    def _post(self, payload):

        request_data = {**payload, "token": self.token}

        try:
            response = requests.post(self.url, json=request_data, timeout=45)

            response.raise_for_status()

            try:
                result = response.json()
            except ValueError as error:
                raise RuntimeError(
                    "Google Apps Script returned an invalid response."
                ) from error

            if not result.get("success"):
                raise RuntimeError(result.get("error", "Google Sheets API failed"))

            return result

        except requests.RequestException as error:
            raise RuntimeError(f"Google Sheets request failed: {error}") from error

    def ping(self):
        return self._post({"action": "ping"})

    def upsert_rows(self, sheet_name, key_column, rows):

        if not isinstance(rows, list) or not rows:
            raise ValueError("No valid records provided.")

        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("Each row must be a dictionary.")

            if not row.get(key_column):
                raise ValueError(f"Missing required key: {key_column}")

        return self._post(
            {
                "action": "upsert_rows",
                "sheet_name": sheet_name,
                "key_column": key_column,
                "rows": rows,
            }
        )


if __name__ == "__main__":

    print("=" * 50)
    print("AI HELP DESK - GOOGLE SHEETS CONNECTION")
    print("=" * 50)

    try:
        sheets = GoogleSheetsClient()
        result = sheets.ping()

        print("CONNECTION SUCCESSFUL!")
        print("Service:", result.get("message"))

    except Exception as error:
        print("CONNECTION FAILED!")
        print("Error:", error)

    print("=" * 50)
