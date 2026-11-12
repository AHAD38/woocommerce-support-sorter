
import os
from dotenv import load_dotenv
from google import genai


# ==========================================
# 1. LOAD GEMINI API KEY
# Supports Windows .env and Streamlit Cloud
# ==========================================

load_dotenv()


def get_api_key():

    # First, check local environment variables
    api_key = os.getenv("GEMINI_API_KEY")

    if api_key and api_key.strip():
        return api_key.strip()

    # If unavailable, check Streamlit Cloud Secrets
    try:
        import streamlit as st

        api_key = st.secrets["GEMINI_API_KEY"]

        if api_key and str(api_key).strip():
            return str(api_key).strip()

    except Exception:
        api_key = None

    raise ValueError(
        "GEMINI_API_KEY not found. "
        "Configure it in your .env file "
        "or Streamlit Cloud Secrets."
    )


API_KEY = get_api_key()


# ==========================================
# 2. INITIALIZE GEMINI CLIENT
# ==========================================

client = genai.Client(
    api_key=API_KEY,
    http_options={
        "api_version": "v1beta"
    }
)

MODEL = "gemini-decision-1"


# ==========================================
# 3. SUPPORT CATEGORIES
# ==========================================

CATEGORIES = {
    "shipping": "Shipping",
    "returns_refunds": "Returns & Refunds",
    "payment_checkout": "Payment & Checkout",
    "product_question": "Product Question",
    "other_unclear": "Other / Unclear"
}


# ==========================================
# 4. CUSTOMER MESSAGE CLASSIFICATION
# ==========================================

def sort_support_message(message):

    if not message or not message.strip():
        raise ValueError(
            "Customer message cannot be empty."
        )

    # Send both classification decisions
    # in a single Gemini API request

    result = client.decisions.create(

        model=MODEL,

        input=message.strip(),

        questions={

            # ----------------------------------
            # MAIN SUPPORT CATEGORY
            # ----------------------------------

            "category": {

                "type": "choice",

                "instructions": (
                    "Choose exactly one main support category. "
                    "When a message contains multiple issues, "
                    "follow these priority rules: "

                    "1. Duplicate charges, incorrect charges, "
                    "overcharging or payment discrepancies must "
                    "be classified as payment_checkout, even when "
                    "shipping or delivery problems are also mentioned. "

                    "2. Explicit return, exchange or refund requests "
                    "must be classified as returns_refunds, unless "
                    "the primary issue is a duplicate or incorrect charge. "

                    "3. Delivery delays, missing parcels and tracking "
                    "problems should be classified as shipping. "

                    "4. Product information and availability questions "
                    "should be classified as product_question. "

                    "Do not classify a message as other_unclear "
                    "just because it contains multiple issues. "

                    "Use other_unclear only when the message is "
                    "genuinely unclear or does not fit any category."
                ),

                "criteria": {

                    "shipping": (
                        "Order delivery, tracking, delayed parcels "
                        "or missing shipments."
                    ),

                    "returns_refunds": (
                        "Product returns, exchanges or refund requests."
                    ),

                    "payment_checkout": (
                        "Payment failures, duplicate charges, "
                        "billing problems or checkout issues."
                    ),

                    "product_question": (
                        "Product information, availability, "
                        "sizes, colors or specifications."
                    ),

                    "other_unclear": (
                        "Unclear messages or issues that do not "
                        "fit the other categories."
                    )
                }
            },


            # ----------------------------------
            # HUMAN REVIEW DECISION
            # ----------------------------------

            "needs_review": {

                "type": "noul",

                "instructions": (
                    "Does this customer message require human "
                    "staff review before taking action?"
                ),

                "criteria": {

                    "true_description": (
                        "Yes: The customer requests a refund, "
                        "reports a possible duplicate or incorrect "
                        "charge, sends an unclear message, or "
                        "mentions multiple separate issues."
                    ),

                    "false_description": (
                        "No: The message is a clear, routine "
                        "shipping question or straightforward "
                        "product information question."
                    )
                }
            }
        }
    )


    # ==========================================
    # 5. EXTRACT GEMINI DECISIONS
    # ==========================================

    category_answer = result.answers["category"]

    review_answer = result.answers["needs_review"]


    category_key = category_answer.choice

    category_confidence = float(
        category_answer.confidence
    )

    review_probability = float(
        review_answer.noul
    )

    review_confidence = float(
        review_answer.confidence
    )


    # ==========================================
    # 6. HUMAN REVIEW LOGIC
    # ==========================================

    needs_review = (

        review_probability >= 0.50

        or review_confidence < 0.70

        or category_confidence < 0.70
    )


    # Low-confidence categories require review

    if category_confidence < 0.70:
        category_key = "other_unclear"


    # ==========================================
    # 7. FINAL CATEGORY
    # ==========================================

    category = CATEGORIES.get(
        category_key,
        "Other / Unclear"
    )


    # ==========================================
    # 8. RETURN CLASSIFICATION RESULTS
    # ==========================================

    return {

        "category": category,

        "category_confidence": category_confidence,

        "needs_review": needs_review,

        "review_confidence": review_confidence,

        "review_probability": review_probability
    }


# ==========================================
# 9. CONNECTION TEST
# ==========================================

if __name__ == "__main__":

    test_message = (
        "My card was charged twice. "
        "Please check my payment."
    )

    print("\nConnecting to Gemini Decisions API...")

    result = sort_support_message(test_message)

    print("\nAI CLASSIFICATION SUCCESSFUL")

    print("--------------------------------")

    print(
        "Customer Message:",
        test_message
    )

    print(
        "Category:",
        result["category"]
    )

    print(
        "Category Confidence:",
        f'{result["category_confidence"]:.2%}'
    )

    print(
        "Needs Human Review:",
        "Yes" if result["needs_review"] else "No"
    )

    print(
        "Review Confidence:",
        f'{result["review_confidence"]:.2%}'
    )

    print("--------------------------------")
