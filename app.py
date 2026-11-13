
import html
import streamlit as st

from gemini_client import sort_support_message


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Support Sorter",
    page_icon="🎟️",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# 2. SESSION STATE
# ============================================================

# Start with an EMPTY customer message.
st.session_state.setdefault("message_input", "")

# No classification result when the app first opens.
st.session_state.setdefault("classification_result", None)

st.session_state.setdefault("error_message", None)
st.session_state.setdefault("technical_error", None)


# ============================================================
# 3. CALLBACKS
# ============================================================

def clear_previous_result():
    """Clear the previous result when the customer edits the message."""

    st.session_state.classification_result = None
    st.session_state.error_message = None
    st.session_state.technical_error = None


def load_example():
    """Fill the input with an example without displaying a result."""

    st.session_state.message_input = (
        "I think you charged me twice."
    )

    st.session_state.classification_result = None
    st.session_state.error_message = None
    st.session_state.technical_error = None


# ============================================================
# 4. RECOMMENDATION LOGIC
# ============================================================

def get_recommendation(category):

    recommendations = {
        "Shipping": (
            "Check the shipping and tracking details before replying."
        ),

        "Returns & Refunds": (
            "Review the return or refund request before taking action."
        ),

        "Payment & Checkout": (
            "Check the payment record before replying."
        ),

        "Product Question": (
            "Confirm the product information before responding."
        ),

        "Other / Unclear": (
            "Review the message and clarify the customer request."
        ),
    }

    return recommendations.get(
        category,
        "Review the customer message before responding."
    )


def get_display_category(category):

    names = {
        "Payment & Checkout": "Payment & checkout",
        "Returns & Refunds": "Returns & refunds",
        "Product Question": "Product question",
        "Other / Unclear": "Other / unclear",
    }

    return names.get(category, category)


# ============================================================
# 5. RESPONSIVE DESIGN CSS
# ============================================================

st.markdown(
    """
    <style>

    /* =========================================
       GLOBAL PAGE
    ========================================= */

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


    /* =========================================
       MAIN WORKSPACE
    ========================================= */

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


    /* =========================================
       HEADER
    ========================================= */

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


    /* =========================================
       DESKTOP LAYOUT
    ========================================= */

    .st-key-main_columns [data-testid="stHorizontalBlock"] {
        align-items: stretch !important;
        gap: 24px !important;
    }

    .st-key-main_columns [data-testid="column"] {
        min-width: 0 !important;
    }


    /* =========================================
       INPUT AND RESULT CARDS
    ========================================= */

    .st-key-input_card,
    .st-key-result_card {
        background: #FFFFFF !important;

        border: 1px solid #E1E8F0 !important;
        border-radius: 12px !important;

        padding: 20px !important;

        min-height: 250px;

        box-sizing: border-box !important;
    }


    /* =========================================
       CARD HEADINGS
    ========================================= */

    .card-heading {
        color: #263449;

        font-size: 16px;
        font-weight: 600;

        line-height: 1.4;

        margin: 0 0 15px;
    }


    /* =========================================
       MESSAGE INPUT
    ========================================= */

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


    /* =========================================
       ACTION BUTTONS
    ========================================= */

    .st-key-action_row [data-testid="stHorizontalBlock"] {
        align-items: center !important;
        gap: 16px !important;
    }

    .st-key-sort_button button {
        background: #6D28D9 !important;
        color: #FFFFFF !important;

        border: 1px solid #6D28D9 !important;
        border-radius: 8px !important;

        min-height: 50px !important;

        font-size: 16px !important;
        font-weight: 600 !important;

        box-shadow: none !important;
    }

    .st-key-sort_button button:hover {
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


    /* =========================================
       RESULT CONTENT
    ========================================= */

    .result-label {
        color: #64748B;

        font-size: 14px;
        font-weight: 500;

        line-height: 1.5;

        margin-bottom: 7px;
    }

    .result-category {
        color: #182238;

        font-size: 22px;
        font-weight: 700;

        line-height: 1.4;

        margin-bottom: 16px;

        overflow-wrap: anywhere;
    }

    .review-badge-row {
        display: flex;
        align-items: center;

        flex-wrap: wrap;
        gap: 12px;

        margin-bottom: 15px;
    }

    .review-label {
        color: #475569;

        font-size: 15px;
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

    .result-note {
        color: #374151;

        font-size: 16px;
        font-weight: 400;

        line-height: 1.65;

        margin: 0;
    }

    .empty-result {
        color: #94A3B8;

        font-size: 15px;
        line-height: 1.7;

        padding: 10px 0;
    }


    /* =========================================
       ALERTS
    ========================================= */

    [data-testid="stAlert"] {
        border-radius: 9px !important;
    }


    /* =========================================
       TABLET
    ========================================= */

    @media screen and (max-width: 1000px) {

        .st-key-app_shell {
            width: 96vw !important;
            padding: 32px 28px !important;
        }

        .st-key-content_area {
            width: 100% !important;
        }

        .st-key-main_columns [data-testid="stHorizontalBlock"] {
            gap: 16px !important;
        }

        .result-category {
            font-size: 19px;
        }
    }


    /* =========================================
       MOBILE
    ========================================= */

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
            width: 100% !important;
            max-width: none !important;

            padding: 0 17px !important;
        }


        /* Mobile heading */

        .hero-title {
            font-size: 26px;
            margin-bottom: 7px;
        }

        .hero-subtitle {
            font-size: 15px;
            line-height: 1.55;

            margin-bottom: 22px;
        }


        /* Stack input and result */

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


        /* Mobile cards */

        .st-key-input_card,
        .st-key-result_card {
            width: 100% !important;

            padding: 16px !important;

            min-height: auto !important;

            border-radius: 10px !important;
        }

        .card-heading {
            font-size: 15px;
            margin-bottom: 12px;
        }


        /* Mobile textarea */

        [data-testid="stTextArea"] textarea {
            min-height: 135px !important;

            font-size: 14px !important;
            padding: 12px !important;
        }


        /* Mobile buttons */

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

        .st-key-sort_button button {
            width: 100% !important;
            min-height: 48px !important;

            font-size: 15px !important;
        }

        .st-key-example_button button {
            width: auto !important;
            justify-content: flex-start !important;

            min-height: 40px !important;
        }


        /* Mobile result */

        .result-category {
            font-size: 19px;
        }

        .result-label {
            font-size: 13px;
        }

        .review-label {
            font-size: 14px;
        }

        .result-note {
            font-size: 14px;
            line-height: 1.6;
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
            '<div class="hero-title">Support Sorter</div>'
            '<p class="hero-subtitle">'
            'Paste a customer message to see where it belongs.'
            '</p>',
            unsafe_allow_html=True,
        )


        # ----------------------------------------------------
        # TWO-COLUMN LAYOUT
        # ----------------------------------------------------

        with st.container(key="main_columns"):

            input_col, result_col = st.columns(
                [1.55, 1],
                gap="large",
            )


            # =================================================
            # CUSTOMER MESSAGE CARD
            # =================================================

            with input_col:

                with st.container(key="input_card"):

                    st.markdown(
                        '<div class="card-heading">'
                        'Customer message'
                        '</div>',
                        unsafe_allow_html=True,
                    )

                    st.text_area(
                        "Customer message",
                        key="message_input",
                        placeholder=(
                            "Example: I think you charged me twice."
                        ),
                        height=155,
                        label_visibility="collapsed",
                        on_change=clear_previous_result,
                    )


                    # -----------------------------------------
                    # ACTION BUTTONS
                    # -----------------------------------------

                    with st.container(key="action_row"):

                        sort_col, example_col = st.columns(
                            [1, 1.15],
                            gap="small",
                        )

                        with sort_col:

                            sort_clicked = st.button(
                                "Sort message",
                                key="sort_button",
                                type="primary",
                                use_container_width=True,
                            )

                        with example_col:

                            st.button(
                                "Try an example",
                                key="example_button",
                                use_container_width=True,
                                on_click=load_example,
                            )


                    # -----------------------------------------
                    # PROCESS CUSTOMER MESSAGE
                    # -----------------------------------------

                    if sort_clicked:

                        message = (
                            st.session_state.message_input.strip()
                        )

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

                                    result = sort_support_message(
                                        message
                                    )

                                st.session_state.classification_result = (
                                    result
                                )

                            except ValueError as error:

                                st.session_state.error_message = str(error)

                                st.session_state.classification_result = None

                            except Exception as error:

                                st.session_state.error_message = (
                                    "Unable to classify the message. "
                                    "Please try again."
                                )

                                st.session_state.technical_error = str(error)

                                st.session_state.classification_result = None


            # =================================================
            # SUGGESTED RESULT CARD
            # =================================================

            with result_col:

                with st.container(key="result_card"):

                    st.markdown(
                        '<div class="card-heading">'
                        'Suggested result'
                        '</div>',
                        unsafe_allow_html=True,
                    )

                    result = st.session_state.classification_result


                    # -----------------------------------------
                    # EMPTY STATE
                    # -----------------------------------------

                    if not result:

                        st.markdown(
                            '<div class="empty-result">'
                            'Your result will appear here. '
                            'Enter a customer message and click '
                            'Sort message to see its suggested '
                            'category and review status.'
                            '</div>',
                            unsafe_allow_html=True,
                        )


                    # -----------------------------------------
                    # ACTUAL AI RESULT
                    # -----------------------------------------

                    else:

                        category = result["category"]

                        needs_review = bool(
                            result["needs_review"]
                        )

                        recommendation = get_recommendation(
                            category
                        )

                        safe_category = html.escape(
                            get_display_category(category)
                        )

                        safe_recommendation = html.escape(
                            recommendation
                        )

                        badge_text = (
                            "Yes" if needs_review else "No"
                        )

                        badge_class = (
                            "yes" if needs_review else "no"
                        )


                        # -------------------------------------
                        # DISPLAY RESULT
                        # -------------------------------------

                        result_html = (
                            '<div class="result-label">'
                            'Suggested category'
                            '</div>'

                            f'<div class="result-category">'
                            f'{safe_category}'
                            '</div>'

                            '<div class="review-badge-row">'

                            '<span class="review-label">'
                            'Needs review'
                            '</span>'

                            f'<span class="review-pill {badge_class}">'
                            f'{badge_text}'
                            '</span>'

                            '</div>'

                            f'<p class="result-note">'
                            f'{safe_recommendation}'
                            '</p>'
                        )

                        st.markdown(
                            result_html,
                            unsafe_allow_html=True,
                        )


        # ====================================================
        # 7. ERROR HANDLING
        # ====================================================

        if st.session_state.error_message:

            st.warning(
                st.session_state.error_message
            )

        if st.session_state.technical_error:

            with st.expander("Technical error details"):

                st.code(
                    st.session_state.technical_error
                )
