
from datetime import datetime, timezone

from google_sheets_client import GoogleSheetsClient


def test_store_insert():
    """Test inserting or updating a store record in Google Sheets."""

    sheets = GoogleSheetsClient()

    timestamp = datetime.now(timezone.utc).isoformat()

    test_store = {
        "store_id": "test_store_001",
        "tenant_id": "test_tenant_001",
        "store_name": "AI Help Desk Connection Test - DELETE ME",
        "platform": "test",
        "store_url": "https://example.com",
        "wordpress_site_url": "https://example.com",
        "woocommerce_enabled": False,
        "timezone": "UTC",
        "currency": "USD",
        "store_status": "test",
        "created_at": timestamp,
        "updated_at": timestamp,
    }

    print("Testing Google Sheets data insertion...")

    result = sheets.upsert_rows(
        sheet_name="Stores",
        key_column="store_id",
        rows=[test_store],
    )

    print("\nINSERTION RESULT:")
    print(result)

    inserted = result.get("inserted", 0)
    updated = result.get("updated", 0)
    skipped = result.get("skipped", 0)

    successful = (inserted + updated == 1) and skipped == 0

    if successful:
        print("\nSUCCESS: Test record inserted or updated!")
    else:
        print("\nWARNING: Check insertion result.")
        print(f"Inserted: {inserted}")
        print(f"Updated: {updated}")
        print(f"Skipped: {skipped}")


if __name__ == "__main__":
    try:
        test_store_insert()
    except Exception as error:
        print("\nTEST FAILED:", error)
