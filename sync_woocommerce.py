import argparse
import html
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from google_sheets_client import GoogleSheetsClient
from woocommerce_client import (
    get_customers,
    get_orders,
    get_products,
)

# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

TENANT_ID = os.getenv(
    "AI_HELP_DESK_TENANT_ID",
    "tenant_001",
).strip()

STORE_ID = os.getenv(
    "AI_HELP_DESK_STORE_ID",
    "store_001",
).strip()

PER_PAGE = 100


# ==========================================
# GENERAL HELPERS
# ==========================================


def current_timestamp():
    return datetime.now(timezone.utc).isoformat()


def clean_text(value):
    value = html.unescape(str(value or ""))
    value = re.sub(r"<[^>]*>", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def safe_number(value):
    if value in (None, ""):
        return ""

    try:
        return float(value)
    except (ValueError, TypeError):
        return ""


def internal_id(record_type, woo_id):
    return f"{record_type}_{STORE_ID}_{woo_id}"


# ==========================================
# WOOCOMMERCE PAGINATION
# ==========================================


def fetch_all_pages(fetch_function, sample=False):
    page = 1

    while True:
        print(f"Fetching page {page}...")

        records = fetch_function(
            page=page,
            per_page=PER_PAGE,
        )

        if not isinstance(records, list):
            raise RuntimeError("WooCommerce returned an invalid response.")

        if not records:
            break

        if sample:
            yield records[:1]
            break

        yield records

        if len(records) < PER_PAGE:
            break

        page += 1


# ==========================================
# CUSTOMER MAPPING
# ==========================================


def map_customer(record):
    woo_id = str(record.get("id", "")).strip()

    if not woo_id:
        raise ValueError("Customer ID is missing.")

    billing = record.get("billing") or {}

    first_name = record.get("first_name", "")
    last_name = record.get("last_name", "")

    full_name = (f"{first_name} {last_name}").strip()

    full_name = (
        full_name
        or record.get("username", "")
        or record.get("email", "")
        or f"Customer {woo_id}"
    )

    return {
        "customer_id": internal_id("customer", woo_id),
        "tenant_id": TENANT_ID,
        "store_id": STORE_ID,
        "woo_customer_id": woo_id,
        "crm_contact_id": "",
        "full_name": full_name,
        "email": record.get("email", ""),
        "phone": billing.get("phone", ""),
        "preferred_channel": "",
        "customer_tags": "",
        "total_orders": record.get("orders_count", 0),
        "last_order_id": "",
        "last_order_date": "",
        "first_seen_at": record.get("date_created_gmt")
        or record.get("date_created", ""),
        "last_seen_at": record.get("date_modified_gmt")
        or record.get("date_modified", ""),
        "consent_status": "",
        "notes": "",
    }


# ==========================================
# ORDER MAPPING
# ==========================================


def map_order(record):
    woo_id = str(record.get("id", "")).strip()

    if not woo_id:
        raise ValueError("Order ID is missing.")

    woo_customer_id = str(record.get("customer", 0)).strip()

    customer_id = ""

    if woo_customer_id not in ("", "0"):
        customer_id = internal_id(
            "customer",
            woo_customer_id,
        )

    status = str(record.get("status", "")).lower()

    # Payment status derived from WooCommerce data.
    if status == "refunded":
        payment_status = "refunded"
    elif status in ("failed", "cancelled"):
        payment_status = status
    elif record.get("date_paid"):
        payment_status = "paid"
    else:
        payment_status = "unpaid"

    # Fulfillment status derived from order status.
    fulfillment_mapping = {
        "completed": "fulfilled",
        "processing": "processing",
        "on-hold": "on_hold",
        "cancelled": "cancelled",
        "refunded": "refunded",
        "failed": "failed",
    }

    fulfillment_status = fulfillment_mapping.get(
        status,
        "unfulfilled",
    )

    shipping_lines = record.get("shipping_lines") or []

    shipping_method = ", ".join(
        line.get("method_title", "")
        for line in shipping_lines
        if line.get("method_title")
    )

    line_items = record.get("line_items") or []

    items_summary = []

    for item in line_items:
        name = item.get("name", "Product")
        quantity = item.get("quantity", 0)
        sku = item.get("sku", "")

        item_text = f"{name} x{quantity}"

        if sku:
            item_text += f" (SKU: {sku})"

        items_summary.append(item_text)

    billing = record.get("billing") or {}

    return {
        "order_id": internal_id("order", woo_id),
        "tenant_id": TENANT_ID,
        "store_id": STORE_ID,
        "woo_order_id": woo_id,
        "order_number": str(record.get("number", woo_id)),
        "customer_id": customer_id,
        "order_status": status,
        "payment_status": payment_status,
        "fulfillment_status": fulfillment_status,
        "currency": record.get("currency", ""),
        "total_amount": safe_number(record.get("total")),
        "created_at": (
            record.get("date_created_gmt") or record.get("date_created", "")
        ),
        "paid_at": record.get("date_paid", ""),
        "completed_at": record.get("date_completed", ""),
        "shipping_method": shipping_method,
        "tracking_number": "",
        "tracking_url": "",
        "billing_email": billing.get("email", ""),
        "billing_phone": billing.get("phone", ""),
        "items_summary": "; ".join(items_summary),
        "last_synced_at": current_timestamp(),
    }


# ==========================================
# PRODUCT MAPPING
# ==========================================


def map_product(record):
    woo_id = str(record.get("id", "")).strip()

    if not woo_id:
        raise ValueError("Product ID is missing.")

    images = record.get("images") or []
    categories = record.get("categories") or []
    attributes = record.get("attributes") or []

    image_url = images[0].get("src", "") if images else ""

    category_names = ", ".join(
        category.get("name", "") for category in categories if category.get("name")
    )

    attribute_details = []

    for attribute in attributes:
        name = attribute.get("name", "")
        options = attribute.get("options") or []

        if name:
            attribute_details.append(f"{name}: {', '.join(options)}")

    stock_quantity = record.get("stock_quantity")

    return {
        "product_id": internal_id("product", woo_id),
        "tenant_id": TENANT_ID,
        "store_id": STORE_ID,
        "sku": record.get("sku", ""),
        "name": record.get("name", ""),
        "product_type": record.get("type", ""),
        "status": record.get("status", ""),
        "description": clean_text(record.get("description", "")),
        "short_description": clean_text(record.get("short_description", "")),
        "price": safe_number(record.get("price")),
        "regular_price": safe_number(record.get("regular_price")),
        "sale_price": safe_number(record.get("sale_price")),
        "currency": "",
        "stock_status": record.get("stock_status", ""),
        "stock_quantity": (stock_quantity if stock_quantity is not None else ""),
        "manage_stock": record.get("manage_stock", False),
        "categories": category_names,
        "attributes": "; ".join(attribute_details),
        "product_url": record.get("permalink", ""),
        "image_url": image_url,
        "date_created": record.get("date_created_gmt")
        or record.get("date_created", ""),
        "date_modified": record.get("date_modified_gmt")
        or record.get("date_modified", ""),
        "last_synced_at": current_timestamp(),
    }


# ==========================================
# GOOGLE SHEETS SYNCHRONIZATION
# ==========================================


def sync_resource(
    sheets,
    resource_name,
    sheet_name,
    key_column,
    fetch_function,
    mapper,
    sample=False,
):
    print("\n" + "=" * 55)
    print(f"SYNCHRONIZING: {resource_name.upper()}")
    print("=" * 55)

    totals = {
        "fetched": 0,
        "inserted": 0,
        "updated": 0,
        "skipped": 0,
    }

    for page_number, records in enumerate(
        fetch_all_pages(fetch_function, sample),
        start=1,
    ):
        mapped_records = [mapper(record) for record in records]

        result = sheets.upsert_rows(
            sheet_name=sheet_name,
            key_column=key_column,
            rows=mapped_records,
        )

        totals["fetched"] += len(records)

        for key in ("inserted", "updated", "skipped"):
            totals[key] += result.get(key, 0)

        print(
            f"Page {page_number}: "
            f"Fetched {len(records)} | "
            f"Inserted {result.get('inserted', 0)} | "
            f"Updated {result.get('updated', 0)} | "
            f"Skipped {result.get('skipped', 0)}"
        )

    print(f"\n{resource_name} synchronization completed.")
    print("Summary:", totals)

    return totals


# ==========================================
# MAIN EXECUTION
# ==========================================


def main():
    parser = argparse.ArgumentParser(
        description="WooCommerce to Google Sheets importer"
    )

    parser.add_argument(
        "--sample",
        action="store_true",
        help="Import only one record per resource.",
    )

    args = parser.parse_args()

    print("\nAI HELP DESK")
    print("WOOCOMMERCE DATA SYNCHRONIZATION")
    print("=" * 55)

    print(f"Tenant ID: {TENANT_ID}")
    print(f"Store ID: {STORE_ID}")

    if args.sample:
        print("\nMODE: SAMPLE IMPORT (one record per resource)")
    else:
        print("\nMODE: FULL HISTORICAL IMPORT")

    sheets = GoogleSheetsClient()

    print("\nChecking Google Sheets connection...")

    ping_result = sheets.ping()

    print("Google Sheets connected:", ping_result)

    # Customers must be imported before orders.
    results = {}

    results["customers"] = sync_resource(
        sheets=sheets,
        resource_name="Customers",
        sheet_name="Customers",
        key_column="customer_id",
        fetch_function=get_customers,
        mapper=map_customer,
        sample=args.sample,
    )

    results["orders"] = sync_resource(
        sheets=sheets,
        resource_name="Orders",
        sheet_name="Orders",
        key_column="order_id",
        fetch_function=get_orders,
        mapper=map_order,
        sample=args.sample,
    )

    results["products"] = sync_resource(
        sheets=sheets,
        resource_name="Products",
        sheet_name="Products",
        key_column="product_id",
        fetch_function=get_products,
        mapper=map_product,
        sample=args.sample,
    )

    print("\n" + "=" * 55)
    print("SYNCHRONIZATION SUMMARY")
    print("=" * 55)

    for resource, summary in results.items():
        print(f"\n{resource.upper()}:")
        print(summary)

    print("\nALL SYNCHRONIZATION TASKS COMPLETED.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("\nSYNCHRONIZATION FAILED!")
        print("Error:", error)
