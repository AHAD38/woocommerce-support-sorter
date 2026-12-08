import os
import uuid

from pathlib import Path
from datetime import datetime, timezone
from dotenv import load_dotenv
from google_sheets_client import GoogleSheetsClient

# ==========================================
# LOAD ENVIRONMENT
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE, override=True)


# ==========================================
# GENERATE EVENT ID
# ==========================================


def generate_event_id():

    return f"EVT-{uuid.uuid4().hex[:10].upper()}"


# ==========================================
# CREATE TICKET EVENT
# ==========================================


def create_ticket_event(
    sheets,
    ticket_id,
    tenant_id,
    store_id,
    event_type,
    old_value="",
    new_value="",
    note="",
):

    event_id = generate_event_id()

    event_timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")

    event = {
        "event_id": event_id,
        "tenant_id": tenant_id,
        "store_id": store_id,
        "ticket_id": ticket_id,
        "conversation_id": "",
        "event_type": event_type,
        "old_value": old_value,
        "new_value": new_value,
        "actor_type": "system",
        "actor_id": "ai_help_desk",
        "note": note,
        "event_timestamp": event_timestamp,
    }

    result = sheets.upsert_rows(
        sheet_name="Ticket_Events", key_column="event_id", rows=[event]
    )

    return {"event_id": event_id, "sheet_result": result}


# ==========================================
# CREATE SUPPORT TICKET
# ==========================================


def create_support_ticket(message, analysis):

    if not message or not message.strip():

        raise ValueError("Customer message is empty.")

    tenant_id = os.getenv("AI_HELP_DESK_TENANT_ID", "").strip()

    store_id = os.getenv("AI_HELP_DESK_STORE_ID", "").strip()

    if not tenant_id:

        raise ValueError("Tenant ID missing in .env")

    if not store_id:

        raise ValueError("Store ID missing in .env")

    # ======================================
    # GENERATE TICKET ID
    # ======================================

    ticket_id = f"TKT-{uuid.uuid4().hex[:10].upper()}"

    # ======================================
    # TIMESTAMP
    # ======================================

    current_time = datetime.now(timezone.utc).isoformat(timespec="seconds")

    # ======================================
    # TICKET SUBJECT
    # ======================================

    clean_message = " ".join(message.strip().split())

    ticket_subject = clean_message[:100]

    if len(clean_message) > 100:

        ticket_subject = ticket_subject[:97] + "..."

    # ======================================
    # ASSIGN SUPPORT TEAM
    # ======================================

    team_mapping = {
        "Shipping": "Shipping",
        "Returns & Refunds": "Returns",
        "Payment & Checkout": "Billing",
        "Product Question": "Product Support",
        "Other / Unclear": "General Support",
    }

    category = analysis.get("category", "Other / Unclear")

    assigned_team = team_mapping.get(category, "General Support")

    # ======================================
    # BUILD TICKET RECORD
    # ======================================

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

    # ======================================
    # CONNECT TO GOOGLE SHEETS
    # ======================================

    sheets = GoogleSheetsClient()

    # ======================================
    # SAVE TICKET
    # ======================================

    ticket_result = sheets.upsert_rows(
        sheet_name="Tickets", key_column="ticket_id", rows=[ticket]
    )

    # ======================================
    # CREATE TICKET CREATED EVENT
    # ======================================

    event_result = create_ticket_event(
        sheets=sheets,
        ticket_id=ticket_id,
        tenant_id=tenant_id,
        store_id=store_id,
        event_type="ticket_created",
        old_value="",
        new_value="open",
        note=(
            "Support ticket created successfully " "from the AI Help Desk application."
        ),
    )

    # ======================================
    # RETURN RESULTS
    # ======================================

    return {
        "ticket_id": ticket_id,
        "sheet_result": ticket_result,
        "event_id": event_result["event_id"],
        "event_result": event_result["sheet_result"],
    }
