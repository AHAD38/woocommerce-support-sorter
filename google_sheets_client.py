
import os
import requests
from dotenv import load_dotenv

load_dotenv()


class GoogleSheetsClient:

    def __init__(self):
        self.url = os.getenv("GOOGLE_SHEETS_WEB_APP_URL")
        self.token = os.getenv("GOOGLE_SHEETS_API_TOKEN")

        if not self.url:
            raise ValueError("Google Sheets URL missing in .env")

        if not self.token:
            raise ValueError("Google Sheets API token missing in .env")

    def _post(self, payload):

        request_data = {
            **payload,
            "token": self.token
        }

        try:
            response = requests.post(
                self.url,
                json=request_data,
                timeout=45
            )

            response.raise_for_status()

            try:
                result = response.json()
            except ValueError:
                raise RuntimeError(
                    "Google Apps Script returned an invalid response."
                )

            if not result.get("success"):
                raise RuntimeError(
                    result.get("error", "Google Sheets API failed")
                )

            return result

        except requests.RequestException as error:
            raise RuntimeError(
                f"Google Sheets request failed: {error}"
            ) from error

    def ping(self):
        return self._post({
            "action": "ping"
        })

    def upsert_rows(self, sheet_name, key_column, rows):

        if not rows:
            raise ValueError("No records provided")

        if not isinstance(rows, list):
            raise ValueError("Rows must be a list")

        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("Each row must be a dictionary")

            if not row.get(key_column):
                raise ValueError(
                    f"Missing required key: {key_column}"
                )

        return self._post({
            "action": "upsert_rows",
            "sheet_name": sheet_name,
            "key_column": key_column,
            "rows": rows
        })


if __name__ == "__main__":

    print("=" * 50)
    print("AI HELP DESK - GOOGLE SHEETS CONNECTION")
    print("=" * 50)

    try:
        sheets = GoogleSheetsClient()

        print("\nTesting Google Sheets API...")

        result = sheets.ping()

        print("\nCONNECTION SUCCESSFUL!")
        print("Service:", result.get("message"))
        print("Status: Connected")

    except Exception as error:

        print("\nCONNECTION FAILED!")
        print("Error:", error)

    print("\n" + "=" * 50)
