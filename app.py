import html
import streamlit as st

import pandas as pd

from dashboard_data import get_tickets

from gemini_client import sort_support_message
from ticket_manager import create_support_ticket

# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Help Desk | Support Sorter",
    page_icon="🎟️",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# 2. SESSION STATE
# ============================================================

st.session_state.setdefault("message_input", "")
st.session_state.setdefault("classification_result", None)
st.session_state.setdefault("error_message", None)
st.session_state.setdefault("technical_error", None)
st.session_state.setdefault("created_ticket_id", None)
st.session_state.setdefault("ticket_error", None)


# ============================================================
# 3. CALLBACKS
# ============================================================


def clear_previous_result():

    st.session_state.classification_result = None
    st.session_state.error_message = None
    st.session_state.technical_error = None
    st.session_state.created_ticket_id = None
    st.session_state.ticket_error = None


def load_example():

    st.session_state.message_input = (
        "My card was charged twice for my order. "
        "The package has not arrived either. "
        "I want a refund for the extra payment."
    )

    clear_previous_result()


# ============================================================
# 4. RECOMMENDATION LOGIC
# ============================================================


def get_recommendation(category):

    recommendations = {
        "Shipping": (
            "Check shipping and tracking details " "before responding to the customer."
        ),
        "Returns & Refunds": (
            "Review the customer's return or refund request " "before taking action."
        ),
        "Payment & Checkout": (
            "Verify the payment record and transaction history " "before responding."
        ),
        "Product Question": (
            "Confirm the product information and availability " "before responding."
        ),
        "Other / Unclear": (
            "Review the customer message and clarify " "the customer's request."
        ),
    }

    return recommendations.get(
        category, "Review the customer message before responding."
    )


def get_display_category(category):

    names = {
        "Payment & Checkout": "Payment & Checkout",
        "Returns & Refunds": "Returns & Refunds",
        "Product Question": "Product Question",
        "Other / Unclear": "Other / Unclear",
    }

    return names.get(category, category)


# ============================================================
# 5. RESPONSIVE DESIGN CSS
# ============================================================

st.markdown(
    """
    <style>

    * {
        box-sizing: border-box;
    }

    .stApp {
        background: #EEF2F6;
        color: #182238;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    #MainMenu,
    footer {
        visibility: hidden;
    }

    [data-testid="stMainBlockContainer"] {
        width: 100% !important;
        max-width: none !important;
        padding: 12px 0 40px !important;
    }

    /* MAIN WORKSPACE */

    .st-key-app_shell {
        width: 94vw !important;
        max-width: 1600px !important;
        margin: 24px auto !important;
        padding: 46px 48px 50px !important;
        background: #F8FAFC !important;
        border: 1px solid #DCE5EF !important;
        border-radius: 18px !important;
        box-shadow: 0 10px 35px rgba(15, 23, 42, 0.04);
        box-sizing: border-box !important;
    }

    .st-key-content_area {
        width: 100% !important;
        max-width: none !important;
        margin: 0 auto !important;
        padding: 0 !important;
    }

    /* HEADER */

    .hero-title {
        color: #182238;
        font-size: 30px;
        font-weight: 700;
        line-height: 1.3;
        letter-spacing: -0.7px;
        margin: 0 0 8px;
    }

    .hero-subtitle {
        color: #64748B;
        font-size: 18px;
        font-weight: 400;
        line-height: 1.5;
        margin: 0 0 30px;
    }

    /* TWO COLUMN LAYOUT */

    .st-key-main_columns [data-testid="stHorizontalBlock"] {
        align-items: stretch !important;
        gap: 24px !important;
    }

    .st-key-main_columns [data-testid="column"] {
        min-width: 0 !important;
    }

    /* CARDS */

    .st-key-input_card,
    .st-key-result_card {
        background: #FFFFFF !important;
        border: 1px solid #E1E8F0 !important;
        border-radius: 12px !important;
        padding: 20px !important;
        min-height: 250px;
        box-sizing: border-box !important;
    }

    .card-heading {
        color: #263449;
        font-size: 16px;
        font-weight: 600;
        line-height: 1.4;
        margin: 0 0 15px;
    }

    /* TEXT INPUT */

    [data-testid="stTextArea"] label {
        display: none !important;
    }

    [data-testid="stTextArea"] textarea {
        background: #FFFFFF !important;
        color: #182238 !important;
        border: 1px solid #DCE4ED !important;
        border-radius: 8px !important;
        padding: 14px !important;
        font-family: inherit !important;
        font-size: 16px !important;
        line-height: 1.6 !important;
        min-height: 155px !important;
        box-shadow: none !important;
        resize: vertical !important;
    }

    [data-testid="stTextArea"] textarea:focus {
        border-color: #A78BFA !important;
        box-shadow: 0 0 0 1px #A78BFA !important;
    }

    [data-testid="stTextArea"] textarea::placeholder {
        color: #94A3B8 !important;
    }

    /* ACTION BUTTONS */

    .st-key-action_row [data-testid="stHorizontalBlock"] {
        align-items: center !important;
        gap: 16px !important;
    }

    .st-key-sort_button button,
    .st-key-create_ticket_button button {
        background: #6D28D9 !important;
        color: #FFFFFF !important;
        border: 1px solid #6D28D9 !important;
        border-radius: 8px !important;
        min-height: 50px !important;
        font-size: 15px !important;
        font-weight: 600 !important;
        box-shadow: none !important;
    }

    .st-key-sort_button button:hover,
    .st-key-create_ticket_button button:hover {
        background: #5B21B6 !important;
        border-color: #5B21B6 !important;
    }

    .st-key-example_button button {
        background: transparent !important;
        color: #64748B !important;
        border: none !important;
        box-shadow: none !important;
        min-height: 50px !important;
        font-size: 15px !important;
        text-decoration: underline !important;
    }

    .st-key-example_button button:hover {
        color: #6D28D9 !important;
    }

    /* RESULTS */

    .result-label {
        color: #64748B;
        font-size: 13px;
        font-weight: 500;
        line-height: 1.5;
        margin-top: 14px;
        margin-bottom: 5px;
    }

    .result-category {
        color: #182238;
        font-size: 21px;
        font-weight: 700;
        line-height: 1.4;
        margin-bottom: 10px;
        overflow-wrap: anywhere;
    }

    .result-note {
        color: #374151;
        font-size: 14px;
        line-height: 1.65;
        margin: 0 0 12px;
        overflow-wrap: anywhere;
    }

    .review-badge-row {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        margin: 14px 0;
    }

    .review-label {
        color: #475569;
        font-size: 14px;
        font-weight: 500;
    }

    .review-pill {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 6px 13px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 600;
        line-height: 1.3;
    }

    .review-pill.yes {
        background: #FFF0B8;
        color: #946200;
    }

    .review-pill.no {
        background: #DCFCE7;
        color: #166534;
    }

    .priority-pill {
        display: inline-block;
        padding: 6px 13px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 700;
        margin-bottom: 10px;
    }

    .priority-pill.urgent {
        background: #FEE2E2;
        color: #991B1B;
    }

    .priority-pill.high {
        background: #FFEDD5;
        color: #9A3412;
    }

    .priority-pill.medium {
        background: #FEF3C7;
        color: #92400E;
    }

    .priority-pill.low {
        background: #DCFCE7;
        color: #166534;
    }

    .empty-result {
        color: #94A3B8;
        font-size: 15px;
        line-height: 1.7;
        padding: 10px 0;
    }

    /* TABLET */

    @media screen and (max-width: 1000px) {

        .st-key-app_shell {
            width: 96vw !important;
            padding: 32px 28px !important;
        }

        .st-key-main_columns [data-testid="stHorizontalBlock"] {
            gap: 16px !important;
        }

        .result-category {
            font-size: 19px;
        }
    }

    /* MOBILE */

    @media screen and (max-width: 760px) {

        [data-testid="stMainBlockContainer"] {
            padding: 6px 0 24px !important;
        }

        .st-key-app_shell {
            width: calc(100% - 20px) !important;
            max-width: 480px !important;
            margin: 8px auto !important;
            padding: 24px 0 26px !important;
            border-radius: 13px !important;
        }

        .st-key-content_area {
            padding: 0 17px !important;
        }

        .hero-title {
            font-size: 26px;
            margin-bottom: 7px;
        }

        .hero-subtitle {
            font-size: 15px;
            line-height: 1.55;
            margin-bottom: 22px;
        }

        .st-key-main_columns [data-testid="stHorizontalBlock"] {
            flex-direction: column !important;
            align-items: stretch !important;
            gap: 14px !important;
        }

        .st-key-main_columns [data-testid="column"] {
            width: 100% !important;
            min-width: 100% !important;
            flex: 1 1 100% !important;
        }

        .st-key-input_card,
        .st-key-result_card {
            width: 100% !important;
            padding: 16px !important;
            min-height: auto !important;
            border-radius: 10px !important;
        }

        [data-testid="stTextArea"] textarea {
            min-height: 135px !important;
            font-size: 14px !important;
            padding: 12px !important;
        }

        .st-key-action_row [data-testid="stHorizontalBlock"] {
            flex-direction: column !important;
            align-items: stretch !important;
            gap: 3px !important;
        }

        .st-key-action_row [data-testid="column"] {
            width: 100% !important;
            min-width: 100% !important;
            flex: 1 1 100% !important;
        }

        .st-key-sort_button button,
        .st-key-create_ticket_button button {
            width: 100% !important;
            min-height: 48px !important;
        }

        .st-key-example_button button {
            width: auto !important;
            justify-content: flex-start !important;
            min-height: 40px !important;
        }

        .result-category {
            font-size: 19px;
        }
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 6. MAIN APPLICATION
# ============================================================

with st.container(key="app_shell"):

    with st.container(key="content_area"):

        # ----------------------------------------------------
        # HEADER
        # ----------------------------------------------------

        st.markdown(
            '<div class="hero-title">AI Help Desk</div>'
            '<p class="hero-subtitle">'
            "Analyze customer messages and create prioritized support tickets."
            "</p>",
            unsafe_allow_html=True,
        )

        # ----------------------------------------------------
        # TWO COLUMN LAYOUT
        # ----------------------------------------------------

        with st.container(key="main_columns"):

            input_col, result_col = st.columns([1.55, 1], gap="large")

            # =================================================
            # CUSTOMER MESSAGE CARD
            # =================================================

            with input_col:

                with st.container(key="input_card"):

                    st.markdown(
                        '<div class="card-heading">' "Customer message" "</div>",
                        unsafe_allow_html=True,
                    )

                    st.text_area(
                        "Customer message",
                        key="message_input",
                        placeholder=("Example: I think you charged me twice."),
                        height=155,
                        label_visibility="collapsed",
                        on_change=clear_previous_result,
                    )

                    # -----------------------------------------
                    # ACTION BUTTONS
                    # -----------------------------------------

                    with st.container(key="action_row"):

                        sort_col, example_col = st.columns([1, 1.15], gap="small")

                        with sort_col:

                            sort_clicked = st.button(
                                "Analyze Message",
                                key="sort_button",
                                type="primary",
                                use_container_width=True,
                            )

                        with example_col:

                            st.button(
                                "Try an Example",
                                key="example_button",
                                use_container_width=True,
                                on_click=load_example,
                            )

                    # -----------------------------------------
                    # GEMINI MESSAGE ANALYSIS
                    # -----------------------------------------

                    if sort_clicked:

                        message = st.session_state.message_input.strip()

                        st.session_state.created_ticket_id = None
                        st.session_state.ticket_error = None

                        if not message:

                            st.session_state.error_message = (
                                "Please enter a customer message."
                            )

                            st.session_state.classification_result = None

                        else:

                            st.session_state.error_message = None
                            st.session_state.technical_error = None

                            try:

                                with st.spinner(
                                    "Gemini AI is analyzing your message..."
                                ):

                                    result = sort_support_message(message)

                                st.session_state.classification_result = result

                            except ValueError as error:

                                st.session_state.error_message = str(error)
                                st.session_state.classification_result = None

                            except Exception as error:

                                st.session_state.error_message = (
                                    "Unable to analyze the message. "
                                    "Please try again."
                                )

                                st.session_state.technical_error = str(error)
                                st.session_state.classification_result = None

            # =================================================
            # AI ANALYSIS RESULT CARD
            # =================================================

            with result_col:

                with st.container(key="result_card"):

                    st.markdown(
                        '<div class="card-heading">' "AI analysis results" "</div>",
                        unsafe_allow_html=True,
                    )

                    result = st.session_state.classification_result

                    # -----------------------------------------
                    # EMPTY STATE
                    # -----------------------------------------

                    if not result:

                        st.markdown(
                            '<div class="empty-result">'
                            "Your AI analysis will appear here. "
                            "Enter a customer message and click "
                            "Analyze Message to begin."
                            "</div>",
                            unsafe_allow_html=True,
                        )

                    # -----------------------------------------
                    # DISPLAY GEMINI ANALYSIS
                    # -----------------------------------------

                    else:

                        category = result.get("category", "Other / Unclear")

                        intent = result.get("intent", "other")

                        priority = result.get("priority", "medium").lower()

                        needs_review = bool(result.get("needs_review", True))

                        recommendation = get_recommendation(category)

                        safe_category = html.escape(get_display_category(category))

                        safe_intent = html.escape(intent.replace("_", " ").title())

                        safe_priority_reason = html.escape(
                            str(result.get("priority_reason", ""))
                        )

                        safe_review_reason = html.escape(
                            str(result.get("review_reason", ""))
                        )

                        safe_recommendation = html.escape(recommendation)

                        category_confidence = float(
                            result.get("category_confidence", 0)
                        )

                        intent_confidence = float(result.get("intent_confidence", 0))

                        priority_confidence = float(
                            result.get("priority_confidence", 0)
                        )

                        badge_text = "Yes" if needs_review else "No"

                        badge_class = "yes" if needs_review else "no"

                        if priority not in ("urgent", "high", "medium", "low"):
                            priority = "medium"

                        # -------------------------------------
                        # RESULT HTML
                        # -------------------------------------

                        result_html = (
                            '<div class="result-label">'
                            "Suggested category"
                            "</div>"
                            f'<div class="result-category">'
                            f"{safe_category}"
                            "</div>"
                            '<div class="result-label">'
                            "Customer intent"
                            "</div>"
                            f'<div class="result-category">'
                            f"{safe_intent}"
                            "</div>"
                            '<div class="result-label">'
                            "Ticket priority"
                            "</div>"
                            f'<span class="priority-pill {priority}">'
                            f"{html.escape(priority.upper())}"
                            "</span>"
                            '<div class="result-label">'
                            "Priority reason"
                            "</div>"
                            f'<p class="result-note">'
                            f"{safe_priority_reason}"
                            "</p>"
                            '<div class="review-badge-row">'
                            '<span class="review-label">'
                            "Needs human review"
                            "</span>"
                            f'<span class="review-pill {badge_class}">'
                            f"{badge_text}"
                            "</span>"
                            "</div>"
                            '<div class="result-label">'
                            "Review reason"
                            "</div>"
                            f'<p class="result-note">'
                            f"{safe_review_reason}"
                            "</p>"
                            '<div class="result-label">'
                            "Classification confidence"
                            "</div>"
                            f'<p class="result-note">'
                            f"Category: {category_confidence:.1%}<br>"
                            f"Intent: {intent_confidence:.1%}<br>"
                            f"Priority: {priority_confidence:.1%}"
                            "</p>"
                            '<div class="result-label">'
                            "Recommended action"
                            "</div>"
                            f'<p class="result-note">'
                            f"{safe_recommendation}"
                            "</p>"
                        )

                        st.markdown(result_html, unsafe_allow_html=True)

                        # -------------------------------------
                        # CREATE SUPPORT TICKET
                        # -------------------------------------

                        st.divider()

                        st.markdown("**Create support ticket**")

                        if st.session_state.created_ticket_id:

                            st.success("Ticket created successfully!")

                            st.code(st.session_state.created_ticket_id)

                        else:

                            if st.button(
                                "Create Ticket",
                                key="create_ticket_button",
                                type="primary",
                                use_container_width=True,
                            ):

                                try:

                                    with st.spinner(
                                        "Saving ticket to Google Sheets..."
                                    ):

                                        ticket_result = create_support_ticket(
                                            message=(st.session_state.message_input),
                                            analysis=result,
                                        )

                                    st.session_state.created_ticket_id = ticket_result[
                                        "ticket_id"
                                    ]

                                    st.session_state.ticket_error = None

                                    st.rerun()

                                except Exception as error:

                                    st.session_state.ticket_error = str(error)

                        if st.session_state.ticket_error:

                            st.error(
                                "Ticket creation failed: "
                                + st.session_state.ticket_error
                            )

        # ====================================================
        # 7. ERROR HANDLING
        # ====================================================

        if st.session_state.error_message:

            st.warning(st.session_state.error_message)

        if st.session_state.technical_error:

            with st.expander("Technical error details"):

                st.code(st.session_state.technical_error)


# ============================================================
# 8. LIVE SUPPORT TICKET DASHBOARD
# ============================================================

# Dashboard-only styling. The Gemini analysis and ticket-creation UI above
# remain unchanged.
st.markdown(
    """
    <style>
    .st-key-dashboard_shell {
        background: #F8FAFC !important;
        border: 1px solid #DCE5EF !important;
        border-radius: 16px !important;
        padding: 26px !important;
        margin-top: 20px !important;
    }
    .dashboard-title {
        color: #182238 !important;
        font-size: 28px;
        font-weight: 750;
        margin: 0 0 6px;
    }
    .dashboard-subtitle {
        color: #64748B !important;
        font-size: 14px;
        margin-bottom: 18px;
    }
    .dashboard-heading {
        color: #263449 !important;
        font-size: 21px;
        font-weight: 700;
        margin: 22px 0 14px;
    }
    .metric-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 14px;
        margin: 12px 0 22px;
    }
    .metric-card {
        background: #FFFFFF;
        border: 1px solid #E1E8F0;
        border-radius: 12px;
        padding: 18px 20px;
    }
    .metric-label {
        color: #64748B !important;
        font-size: 13px;
        font-weight: 600;
        margin-bottom: 8px;
    }
    .metric-value {
        color: #182238 !important;
        font-size: 31px;
        font-weight: 750;
        line-height: 1.2;
    }
    .priority-chart {
        background: #FFFFFF;
        border: 1px solid #E1E8F0;
        border-radius: 12px;
        padding: 20px;
        display: flex;
        flex-direction: column;
        gap: 15px;
        margin: 10px 0 20px;
    }
    .priority-row {
        display: grid;
        grid-template-columns: 90px minmax(0, 1fr) 30px;
        align-items: center;
        gap: 12px;
    }
    .priority-name, .priority-number {
        color: #475569 !important;
        font-size: 13px;
        font-weight: 650;
    }
    .priority-number { text-align: right; }
    .priority-track {
        height: 13px;
        background: #E9EEF5;
        border-radius: 20px;
        overflow: hidden;
    }
    .priority-fill { height: 100%; border-radius: 20px; }
    .ticket-table-wrap {
        width: 100%;
        overflow-x: auto;
        background: #FFFFFF;
        border: 1px solid #E1E8F0;
        border-radius: 12px;
        margin: 10px 0 20px;
    }
    .ticket-table {
        width: 100%;
        min-width: 760px;
        border-collapse: collapse;
        background: #FFFFFF;
        font-size: 13px;
    }
    .ticket-table th {
        background: #F1F5F9;
        color: #334155 !important;
        text-align: left;
        padding: 13px 14px;
        border-bottom: 1px solid #DCE5EF;
        white-space: nowrap;
    }
    .ticket-table td {
        background: #FFFFFF;
        color: #334155 !important;
        padding: 13px 14px;
        border-bottom: 1px solid #E8EDF3;
        vertical-align: top;
        line-height: 1.5;
    }
    .ticket-table tbody tr:last-child td { border-bottom: 0; }
    .ticket-table tbody tr:hover td { background: #F8FAFC; }
    .ticket-table td:first-child {
        font-weight: 650;
        white-space: nowrap;
    }
    .ticket-badge {
        display: inline-block;
        padding: 4px 9px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 700;
        white-space: nowrap;
    }
    .p-urgent { background: #FEE2E2; color: #991B1B !important; }
    .p-high { background: #FFEDD5; color: #9A3412 !important; }
    .p-medium { background: #FEF3C7; color: #92400E !important; }
    .p-low { background: #DCFCE7; color: #166534 !important; }
    .p-other { background: #E2E8F0; color: #475569 !important; }
    .s-open { background: #DBEAFE; color: #1D4ED8 !important; }
    .s-progress { background: #EDE9FE; color: #6D28D9 !important; }
    .s-done { background: #DCFCE7; color: #166534 !important; }
    .s-other { background: #E2E8F0; color: #475569 !important; }
    .dashboard-empty {
        background: #FFFFFF;
        color: #64748B !important;
        border: 1px dashed #CBD5E1;
        border-radius: 10px;
        padding: 16px;
    }
    .st-key-dashboard_shell [data-testid="stSelectbox"] label {
        color: #475569 !important;
        font-weight: 600 !important;
    }
    .st-key-dashboard_shell [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background: #FFFFFF !important;
        color: #182238 !important;
        border-color: #CBD5E1 !important;
    }
    .st-key-dashboard_shell [data-testid="stSelectbox"] [data-baseweb="select"] * {
        color: #182238 !important;
    }
    .st-key-refresh_dashboard button {
        background: #6D28D9 !important;
        color: #FFFFFF !important;
        border: 1px solid #6D28D9 !important;
        border-radius: 8px !important;
        font-weight: 650 !important;
    }
    @media (max-width: 900px) {
        .metric-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .st-key-dashboard_shell { padding: 20px !important; }
    }
    @media (max-width: 600px) {
        .metric-card { padding: 14px; }
        .metric-value { font-size: 26px; }
        .dashboard-title { font-size: 24px; }
        .priority-row { grid-template-columns: 76px minmax(0, 1fr) 24px; gap: 8px; }
        .st-key-dashboard_shell { padding: 15px !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def dashboard_bool(value):
    if isinstance(value, bool):
        return value
    return str(value or "").strip().lower() in ("true", "yes", "1", "y")


def dashboard_text(value):
    return "" if value is None else str(value).strip()


def dashboard_priority(value):
    text = dashboard_text(value)
    return text.title() if text else "Unspecified"


def dashboard_status(value):
    text = dashboard_text(value)
    return text.replace("_", " ").title() if text else "Unspecified"


def render_ticket_table(headers, records):
    """Render a light-themed table; escape all values before displaying."""
    if not records:
        st.markdown(
            '<div class="dashboard-empty">No records to display.</div>',
            unsafe_allow_html=True,
        )
        return

    header_html = "".join(f"<th>{html.escape(str(header))}</th>" for header in headers)
    body_html = []

    for record in records:
        cell_html = []

        for header in headers:
            raw_value = record.get(header, "")
            value = "" if raw_value is None else str(raw_value)
            safe_value = html.escape(value)

            if header == "Priority":
                priority_key = value.lower().strip()
                if priority_key not in {"urgent", "high", "medium", "low"}:
                    priority_key = "other"
                rendered = (
                    f'<span class="ticket-badge p-{priority_key}">'
                    f"{safe_value}</span>"
                )

            elif header == "Status":
                status_key = value.lower().strip()
                if status_key == "open":
                    badge_class = "s-open"
                elif status_key in {"in progress", "in-progress"}:
                    badge_class = "s-progress"
                elif status_key in {"resolved", "closed", "completed"}:
                    badge_class = "s-done"
                else:
                    badge_class = "s-other"

                rendered = (
                    f'<span class="ticket-badge {badge_class}">' f"{safe_value}</span>"
                )
            else:
                rendered = safe_value

            cell_html.append(f"<td>{rendered}</td>")

        body_html.append("<tr>" + "".join(cell_html) + "</tr>")

    table_html = (
        '<div class="ticket-table-wrap"><table class="ticket-table">'
        f"<thead><tr>{header_html}</tr></thead>"
        f"<tbody>{''.join(body_html)}</tbody>"
        "</table></div>"
    )
    st.markdown(table_html, unsafe_allow_html=True)


st.divider()

with st.container(key="dashboard_shell", border=True):
    st.markdown(
        '<div class="dashboard-title">Support Ticket Dashboard</div>'
        '<div class="dashboard-subtitle">'
        "Live support ticket records retrieved from Google Sheets."
        "</div>",
        unsafe_allow_html=True,
    )

    refresh_col, _ = st.columns([1, 3])
    with refresh_col:
        st.button(
            "Refresh Dashboard",
            key="refresh_dashboard",
            type="primary",
            use_container_width=True,
        )

    try:
        with st.spinner("Loading support tickets..."):
            tickets = get_tickets(limit=5000)
    except Exception as error:
        tickets = []
        st.error("Unable to load tickets from Google Sheets.")
        with st.expander("Technical details"):
            st.code(str(error))

    if tickets:
        closed_statuses = {"resolved", "closed", "cancelled", "completed"}
        total_tickets = len(tickets)

        open_tickets = sum(
            1
            for ticket in tickets
            if dashboard_text(ticket.get("ticket_status")).lower()
            and dashboard_text(ticket.get("ticket_status")).lower()
            not in closed_statuses
        )

        urgent_tickets = sum(
            1
            for ticket in tickets
            if dashboard_priority(ticket.get("priority")) == "Urgent"
        )

        review_tickets = sum(
            1 for ticket in tickets if dashboard_bool(ticket.get("needs_human_review"))
        )

        st.markdown(
            '<div class="dashboard-heading">Overview</div>',
            unsafe_allow_html=True,
        )

        metrics = [
            ("Total Tickets", total_tickets),
            ("Open Tickets", open_tickets),
            ("Urgent Tickets", urgent_tickets),
            ("Human Review", review_tickets),
        ]

        metric_html = "".join(
            '<div class="metric-card">'
            f'<div class="metric-label">{html.escape(label)}</div>'
            f'<div class="metric-value">{value}</div>'
            "</div>"
            for label, value in metrics
        )
        st.markdown(
            f'<div class="metric-grid">{metric_html}</div>',
            unsafe_allow_html=True,
        )

        st.divider()

        st.markdown(
            '<div class="dashboard-heading">Ticket Priority Breakdown</div>',
            unsafe_allow_html=True,
        )

        priority_order = ["Urgent", "High", "Medium", "Low"]
        priority_counts = {
            priority: sum(
                1
                for ticket in tickets
                if dashboard_priority(ticket.get("priority")) == priority
            )
            for priority in priority_order
        }
        max_count = max(priority_counts.values(), default=0)

        priority_colors = {
            "Urgent": "#DC2626",
            "High": "#EA580C",
            "Medium": "#D97706",
            "Low": "#16A34A",
        }

        chart_rows = []
        for priority in priority_order:
            count = priority_counts[priority]
            width = (count / max_count * 100) if max_count else 0
            chart_rows.append(
                '<div class="priority-row">'
                f'<div class="priority-name">{priority}</div>'
                '<div class="priority-track">'
                f'<div class="priority-fill" style="width:{width:.1f}%;'
                f'background:{priority_colors[priority]};"></div>'
                "</div>"
                f'<div class="priority-number">{count}</div>'
                "</div>"
            )

        st.markdown(
            f'<div class="priority-chart">{"".join(chart_rows)}</div>',
            unsafe_allow_html=True,
        )

        st.divider()

        st.markdown(
            '<div class="dashboard-heading">Human Review Queue</div>',
            unsafe_allow_html=True,
        )

        review_queue = [
            ticket
            for ticket in tickets
            if dashboard_bool(ticket.get("needs_human_review"))
        ]

        if review_queue:
            review_records = [
                {
                    "Ticket ID": ticket.get("ticket_id", ""),
                    "Subject": ticket.get("ticket_subject", ""),
                    "Category": ticket.get("category", ""),
                    "Priority": dashboard_priority(ticket.get("priority")),
                    "Review Reason": ticket.get("review_reason", ""),
                    "Status": dashboard_status(ticket.get("ticket_status")),
                }
                for ticket in review_queue
            ]

            render_ticket_table(
                [
                    "Ticket ID",
                    "Subject",
                    "Category",
                    "Priority",
                    "Review Reason",
                    "Status",
                ],
                review_records,
            )
        else:
            st.markdown(
                '<div class="dashboard-empty">'
                "No tickets currently require human review."
                "</div>",
                unsafe_allow_html=True,
            )

        st.divider()

        st.markdown(
            '<div class="dashboard-heading">All Support Tickets</div>',
            unsafe_allow_html=True,
        )

        filter1, filter2, filter3 = st.columns(3)

        priorities = sorted(
            {
                dashboard_priority(ticket.get("priority"))
                for ticket in tickets
                if dashboard_text(ticket.get("priority"))
            }
        )
        categories = sorted(
            {
                dashboard_text(ticket.get("category"))
                for ticket in tickets
                if dashboard_text(ticket.get("category"))
            }
        )
        statuses = sorted(
            {
                dashboard_status(ticket.get("ticket_status"))
                for ticket in tickets
                if dashboard_text(ticket.get("ticket_status"))
            }
        )

        with filter1:
            selected_priority = st.selectbox(
                "Filter by priority",
                ["All"] + priorities,
                key="dashboard_priority_filter",
            )
        with filter2:
            selected_category = st.selectbox(
                "Filter by category",
                ["All"] + categories,
                key="dashboard_category_filter",
            )
        with filter3:
            selected_status = st.selectbox(
                "Filter by status",
                ["All"] + statuses,
                key="dashboard_status_filter",
            )

        filtered_tickets = []
        for ticket in tickets:
            priority = dashboard_priority(ticket.get("priority"))
            category = dashboard_text(ticket.get("category"))
            status = dashboard_status(ticket.get("ticket_status"))

            if selected_priority != "All" and priority != selected_priority:
                continue
            if selected_category != "All" and category != selected_category:
                continue
            if selected_status != "All" and status != selected_status:
                continue

            filtered_tickets.append(ticket)

        ticket_records = [
            {
                "Ticket ID": ticket.get("ticket_id", ""),
                "Subject": ticket.get("ticket_subject", ""),
                "Category": ticket.get("category", ""),
                "Priority": dashboard_priority(ticket.get("priority")),
                "Assigned Team": ticket.get("assigned_team", ""),
                "Status": dashboard_status(ticket.get("ticket_status")),
                "Created At": ticket.get("created_at", ""),
            }
            for ticket in filtered_tickets
        ]

        st.caption(f"Showing {len(filtered_tickets)} of {total_tickets} tickets.")

        if ticket_records:
            render_ticket_table(
                [
                    "Ticket ID",
                    "Subject",
                    "Category",
                    "Priority",
                    "Assigned Team",
                    "Status",
                    "Created At",
                ],
                ticket_records,
            )
        else:
            st.info("No tickets match the selected filters.")

    else:
        st.info(
            "No support tickets found. "
            "Create your first ticket to populate the dashboard."
        )
