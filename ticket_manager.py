import os
import uuid

from pathlib import Path
from datetime import datetime, timezone
from dotenv import load_dotenv

from google_sheets_client import GoogleSheetsClient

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


def create_support_ticket(message, analysis):

    if not message or not message.strip():
        raise ValueError("Customer message is empty.")

    tenant_id = get_config("AI_HELP_DESK_TENANT_ID")
    store_id = get_config("AI_HELP_DESK_STORE_ID")

    if not tenant_id:
        raise ValueError("Tenant ID missing in .env or Streamlit Secrets.")

    if not store_id:
        raise ValueError("Store ID missing in .env or Streamlit Secrets.")

    ticket_id = f"TKT-{uuid.uuid4().hex[:10].upper()}"

    current_time = datetime.now(timezone.utc).isoformat(timespec="seconds")

    clean_message = " ".join(message.strip().split())

    ticket_subject = clean_message[:100]

    if len(clean_message) > 100:
        ticket_subject = ticket_subject[:97] + "..."

    team_mapping = {
        "Shipping": "Shipping",
        "Returns & Refunds": "Returns",
        "Payment & Checkout": "Billing",
        "Product Question": "Product Support",
        "Other / Unclear": "General Support",
    }

    category = analysis.get("category", "Other / Unclear")

    assigned_team = team_mapping.get(category, "General Support")

    ticket = {
        "ticket_id": ticket_id,
        "tenant_id": tenant_id,
        "store_id": store_id,
        "conversation_id": "",
        "customer_id": "",
        "order_id": "",
        "ticket_subject": ticket_subject,
        "description_summary": clean_message[:1500],
        "category": category,
        "intent": analysis.get("intent", "other"),
        "priority": analysis.get("priority", "medium"),
        "priority_reason": analysis.get("priority_reason", ""),
        "needs_human_review": bool(analysis.get("needs_review", True)),
        "review_reason": analysis.get("review_reason", ""),
        "ticket_status": "open",
        "assigned_team": assigned_team,
        "assigned_agent_id": "",
        "source_channel": "manual_app",
        "created_at": current_time,
        "updated_at": current_time,
        "first_response_at": "",
        "last_response_at": "",
        "due_at": "",
        "resolved_at": "",
        "resolution_summary": "",
        "reopened_count": 0,
    }

    sheets = GoogleSheetsClient()

    ticket_result = sheets.upsert_rows(
        sheet_name="Tickets", key_column="ticket_id", rows=[ticket]
    )

    # Record initial ticket creation event.
    event = {
        "event_id": f"EVT-{uuid.uuid4().hex[:10].upper()}",
        "tenant_id": tenant_id,
        "store_id": store_id,
        "ticket_id": ticket_id,
        "conversation_id": "",
        "event_type": "ticket_created",
        "old_value": "",
        "new_value": "open",
        "actor_type": "system",
        "actor_id": "streamlit_app",
        "note": "Initial support ticket created.",
        "event_timestamp": current_time,
    }

    event_error = None

    try:
        sheets.upsert_rows(
            sheet_name="Ticket_Events", key_column="event_id", rows=[event]
        )
    except Exception as error:
        # The ticket has already been saved.
        # Do not report ticket creation as failed.
        event_error = str(error)

    return {
        "ticket_id": ticket_id,
        "sheet_result": ticket_result,
        "event_error": event_error,
    }
