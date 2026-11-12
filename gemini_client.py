
import os

from dotenv import load_dotenv
from google import genai


# =========================================================
# 1. ENVIRONMENT CONFIGURATION
# =========================================================


load_dotenv()

# First, check the local environment variable
API_KEY = os.getenv("GEMINI_API_KEY")

# If unavailable, check Streamlit Cloud secrets
if not API_KEY:
    try:
        import streamlit as st
        API_KEY = st.secrets["GEMINI_API_KEY"]
    except Exception:
        API_KEY = None

# Stop if the API key is unavailable
if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. "
        "Configure it in .env or Streamlit Secrets."
    )


# =========================================================
# 2. GEMINI CLIENT CONFIGURATION
# =========================================================

client = genai.Client(
    api_key=API_KEY,
    http_options={"api_version": "v1beta"}
)

MODEL = "gemini-decision-1"


# =========================================================
# 3. SUPPORT CATEGORIES
# =========================================================

CATEGORIES = {
    "shipping": "Shipping",
    "returns_refunds": "Returns & Refunds",
    "payment_checkout": "Payment & Checkout",
    "product_question": "Product Question",
    "other_unclear": "Other / Unclear"
}


# =========================================================
# 4. CATEGORY INSTRUCTIONS
# =========================================================

CATEGORY_INSTRUCTIONS = (
    "Choose exactly one main support category for the "
    "customer message.\n\n"

    "Follow these category priority rules:\n\n"

    "1. PAYMENT & CHECKOUT:\n"
    "Select payment_checkout when the customer reports "
    "duplicate charges, incorrect charges, overcharging, "
    "billing discrepancies, payment failures or checkout "
    "problems. This category takes priority over shipping "
    "when a duplicate or incorrect payment is mentioned, "
    "even if the customer also reports a delivery problem.\n\n"

    "2. RETURNS & REFUNDS:\n"
    "Select returns_refunds when the customer requests "
    "a product return, exchange, replacement or refund. "
    "However, if the primary issue is a duplicate or "
    "incorrect payment charge, select payment_checkout.\n\n"

    "3. SHIPPING:\n"
    "Select shipping when the customer asks about order "
    "delivery, tracking, delayed parcels, missing shipments "
    "or delivery instructions, without a higher-priority "
    "payment problem.\n\n"

    "4. PRODUCT QUESTION:\n"
    "Select product_question when the customer asks about "
    "product information, availability, sizes, colors, "
    "compatibility or specifications.\n\n"

    "5. OTHER / UNCLEAR:\n"
    "Select other_unclear only when the message is genuinely "
    "unclear or does not fit any of the four categories.\n\n"

    "IMPORTANT:\n"
    "Do not classify a message as other_unclear simply "
    "because it contains multiple issues. Identify the "
    "main issue using the priority rules above."
)


# =========================================================
# 5. MAIN CLASSIFICATION FUNCTION
# =========================================================

def sort_support_message(message):

    # Validate customer message
    if not isinstance(message, str) or not message.strip():
        raise ValueError(
            "Customer message cannot be empty."
        )

    message = message.strip()

    # -----------------------------------------------------
    # Send both decisions in one Gemini API request
    # -----------------------------------------------------

    result = client.decisions.create(

        model=MODEL,

        input=message,

        questions={

            # CATEGORY DECISION
            "category": {

                "type": "choice",

                "instructions": CATEGORY_INSTRUCTIONS,

                "criteria": {

                    "shipping": (
                        "Order delivery, tracking, delayed parcels, "
                        "missing shipments or delivery instructions. "
                        "Do not select this if a duplicate or "
                        "incorrect payment is the main issue."
                    ),

                    "returns_refunds": (
                        "Product returns, exchanges, replacements "
                        "or refund requests, unless the main issue "
                        "is a duplicate or incorrect payment."
                    ),

                    "payment_checkout": (
                        "Payment failures, duplicate charges, "
                        "incorrect charges, overcharging, billing "
                        "discrepancies or checkout issues. Select "
                        "this even when a shipping problem is "
                        "mentioned alongside a duplicate charge."
                    ),

                    "product_question": (
                        "Product information, availability, "
                        "sizes, colors, compatibility or "
                        "specifications."
                    ),

                    "other_unclear": (
                        "Genuinely unclear messages or issues "
                        "that do not fit any other category."
                    )
                }
            },

            # HUMAN REVIEW DECISION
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
                        "product information question, with no "
                        "other issue requiring human attention."
                    )
                }
            }
        }
    )

    # =====================================================
    # 6. EXTRACT AI DECISIONS
    # =====================================================

    category_answer = result.answers["category"]

    review_answer = result.answers["needs_review"]

    category_key = str(
        category_answer.choice
    ).strip()

    category_confidence = float(
        category_answer.confidence
    )

    review_probability = float(
        review_answer.noul
    )

    review_confidence = float(
        review_answer.confidence
    )

    # =====================================================
    # 7. CONFIDENCE AND REVIEW LOGIC
    # =====================================================

    needs_review = (
        review_probability >= 0.50
        or review_confidence < 0.70
        or category_confidence < 0.70
    )

    # Unknown categories require human review
    if category_key not in CATEGORIES:

        category_key = "other_unclear"

        needs_review = True

    # Low-confidence categories require human review
    if category_confidence < 0.70:

        category_key = "other_unclear"

        needs_review = True

    category = CATEGORIES[category_key]

    # =====================================================
    # 8. RETURN CLASSIFICATION RESULTS
    # =====================================================

    return {

        "category": category,

        "category_confidence": category_confidence,

        "needs_review": needs_review,

        "review_confidence": review_confidence,

        "review_probability": review_probability
    }


# =========================================================
# 9. STANDALONE API TEST
# =========================================================

if __name__ == "__main__":

    test_message = (
        "My card was charged twice. "
        "Please check my payment."
    )

    print("\nConnecting to Gemini Decisions API...")

    result = sort_support_message(test_message)

    print("\nAI CLASSIFICATION SUCCESSFUL")

    print("--------------------------------")

    print("Customer Message:", test_message)

    print("Category:", result["category"])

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
