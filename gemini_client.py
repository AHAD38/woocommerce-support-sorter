import os
from dotenv import load_dotenv
from google import genai

load_dotenv()


# ==================================================
# 1. GEMINI CONFIGURATION
# ==================================================


def get_api_key():

    api_key = os.getenv("GEMINI_API_KEY")

    if api_key and api_key.strip():
        return api_key.strip()

    try:
        import streamlit as st

        api_key = st.secrets["GEMINI_API_KEY"]

        if api_key:
            return str(api_key).strip()

    except Exception:
        pass

    raise ValueError("GEMINI_API_KEY is missing.")


client = genai.Client(api_key=get_api_key(), http_options={"api_version": "v1beta"})

MODEL = "gemini-decision-1"


# ==================================================
# 2. CATEGORIES AND PRIORITIES
# ==================================================

CATEGORIES = {
    "shipping": "Shipping",
    "returns_refunds": "Returns & Refunds",
    "payment_checkout": "Payment & Checkout",
    "product_question": "Product Question",
    "other_unclear": "Other / Unclear",
}

PRIORITIES = {"urgent": 4, "high": 3, "medium": 2, "low": 1}


# ==================================================
# 3. HELPER FUNCTIONS
# ==================================================


def contains_any(message, keywords):

    return any(keyword in message for keyword in keywords)


def build_result(
    category, intent, priority, reason, needs_review=True, method="rule_based"
):

    review_reason = (
        reason
        if needs_review
        else "Routine customer enquiry. No immediate human review required."
    )

    return {
        "category": CATEGORIES[category],
        "category_confidence": 0.99,
        "intent": intent,
        "intent_confidence": 0.99,
        "priority": priority,
        "priority_confidence": 0.99,
        "priority_reason": reason,
        "needs_review": needs_review,
        "review_confidence": 0.99,
        "review_probability": (0.99 if needs_review else 0.01),
        "review_reason": review_reason,
        "classification_method": method,
    }


# ==================================================
# 4. RULE-BASED CLASSIFICATION
# ==================================================


def classify_with_rules(message):

    text = message.lower().strip()

    # ----------------------------------------------
    # RULE 1: UNAUTHORIZED PAYMENT / FRAUD
    # ----------------------------------------------

    unauthorized_keywords = [
        "unauthorized payment",
        "unauthorised payment",
        "fraudulent charge",
        "unknown transaction",
        "unknown charge",
        "someone used my card",
        "card was stolen",
        "account hacked",
        "payment without my permission",
        "charged without my permission",
    ]

    if contains_any(text, unauthorized_keywords):

        return build_result(
            "payment_checkout",
            "unauthorized_payment",
            "urgent",
            "Possible unauthorized transaction requires immediate investigation.",
        )

    # ----------------------------------------------
    # RULE 2: DUPLICATE PAYMENT
    # ----------------------------------------------

    duplicate_keywords = [
        "charged twice",
        "charged two times",
        "double charged",
        "duplicate charge",
        "charged more than once",
        "charged me twice",
        "two charges",
        "same payment twice",
        "charged 2 times",
        "extra payment",
        "payment twice",
        "billed twice",
    ]

    if contains_any(text, duplicate_keywords):

        return build_result(
            "payment_checkout",
            "duplicate_charge",
            "high",
            "Possible duplicate charge requires payment verification.",
        )

    # ----------------------------------------------
    # RULE 3: PAYMENT FAILURE
    # ----------------------------------------------

    payment_keywords = [
        "payment failed",
        "payment failure",
        "card declined",
        "transaction declined",
        "payment not working",
        "cannot pay",
        "can't pay",
        "unable to pay",
        "checkout payment error",
        "charged but order failed",
    ]

    if contains_any(text, payment_keywords):

        return build_result(
            "payment_checkout",
            "payment_failure",
            "high",
            "Payment failure requires prompt investigation.",
        )

    # ----------------------------------------------
    # RULE 4: REFUND REQUEST
    # ----------------------------------------------

    refund_keywords = [
        "refund",
        "money back",
        "return my money",
        "want my money back",
        "reimburse",
    ]

    if contains_any(text, refund_keywords):

        return build_result(
            "returns_refunds",
            "refund_request",
            "high",
            "Refund request requires human verification and approval.",
        )

    # ----------------------------------------------
    # RULE 5: RETURN OR EXCHANGE
    # ----------------------------------------------

    return_keywords = [
        "return this product",
        "return the product",
        "want to return",
        "exchange this",
        "product exchange",
        "replace this product",
        "wrong size",
        "wrong item",
    ]

    if contains_any(text, return_keywords):

        return build_result(
            "returns_refunds",
            "return_exchange",
            "medium",
            "Return or exchange request requires staff review.",
        )

    # ----------------------------------------------
    # RULE: DELIVERY ADDRESS CHANGE
    # ----------------------------------------------

    address_keywords = [
        "change delivery address",
        "change my address",
        "update delivery address",
        "change shipping address",
        "correct my address",
        "wrong delivery address",
        "change the delivery address",
        "change address before it ships",
    ]

    if contains_any(text, address_keywords):

        return build_result(
            "shipping",
            "shipping_address_change",
            "medium",
            "Customer requests a delivery address change before dispatch.",
        )

    # ----------------------------------------------
    # RULE 6: MISSING PARCEL
    # ----------------------------------------------

    missing_keywords = [
        "parcel missing",
        "package missing",
        "order missing",
        "never received",
        "not received",
        "has not arrived",
        "hasn't arrived",
        "never arrived",
        "where is my package",
        "where is my parcel",
        "lost package",
        "lost parcel",
    ]

    if contains_any(text, missing_keywords):

        return build_result(
            "shipping",
            "missing_parcel",
            "high",
            "Missing parcel requires shipping investigation.",
        )

    # ----------------------------------------------
    # RULE 7: DELIVERY DELAY
    # ----------------------------------------------

    delay_keywords = [
        "delivery delayed",
        "delivery delay",
        "late delivery",
        "order delayed",
        "delayed order",
        "taking too long",
        "not delivered yet",
        "delivery is late",
    ]

    if contains_any(text, delay_keywords):

        return build_result(
            "shipping",
            "delivery_delay",
            "medium",
            "Delivery delay requires shipping follow-up.",
        )

    # ----------------------------------------------
    # RULE 8: TRACKING
    # ----------------------------------------------

    tracking_keywords = [
        "tracking number",
        "track my order",
        "track my package",
        "track my parcel",
        "where is my order",
        "shipping status",
        "delivery status",
    ]

    if contains_any(text, tracking_keywords):

        return build_result(
            "shipping", "tracking_request", "low", "Routine tracking enquiry."
        )

    # ----------------------------------------------
    # RULE 9: DAMAGED OR DEFECTIVE PRODUCT
    # ----------------------------------------------

    defect_keywords = [
        "damaged product",
        "product damaged",
        "defective product",
        "broken product",
        "arrived broken",
        "wrong product",
        "product is faulty",
        "faulty item",
    ]

    if contains_any(text, defect_keywords):

        return build_result(
            "product_question",
            "product_defect",
            "high",
            "Damaged or defective product requires human review.",
        )

    # ----------------------------------------------
    # RULE 10: PRODUCT AVAILABILITY
    # ----------------------------------------------

    availability_keywords = [
        "in stock",
        "out of stock",
        "available in stock",
        "product availability",
        "when will it be available",
        "restock",
    ]

    if contains_any(text, availability_keywords):

        return build_result(
            "product_question",
            "product_availability",
            "low",
            "Routine product availability enquiry.",
            needs_review=False,
        )

    # ----------------------------------------------
    # RULE 11: PRODUCT INFORMATION
    # ----------------------------------------------

    product_keywords = [
        "product details",
        "product specifications",
        "what are the features",
        "product information",
        "what size",
        "what color",
        "what colour",
    ]

    if contains_any(text, product_keywords):

        return build_result(
            "product_question",
            "product_information",
            "low",
            "Routine product information enquiry.",
            needs_review=False,
        )

    # No clear rule matched: use Gemini.

    return None


# ==================================================
# 5. GEMINI CLASSIFICATION
# ==================================================


def classify_with_gemini(message):

    result = client.decisions.create(
        model=MODEL,
        input=message,
        questions={
            "category": {
                "type": "choice",
                "instructions": (
                    "Select exactly one main support category. "
                    "Duplicate charges and billing discrepancies "
                    "belong to payment_checkout. Refund requests "
                    "belong to returns_refunds. Delivery and tracking "
                    "issues belong to shipping. Product questions "
                    "belong to product_question."
                ),
                "criteria": {
                    "shipping": "Delivery, tracking, delays and missing parcels.",
                    "returns_refunds": "Refunds, returns and product exchanges.",
                    "payment_checkout": "Payments, billing, duplicate charges and checkout.",
                    "product_question": "Product details, availability and specifications.",
                    "other_unclear": "Genuinely unclear or unrelated enquiries.",
                },
            },
            "intent": {
                "type": "choice",
                "instructions": ("Identify the primary customer support intent."),
                "criteria": {
                    "duplicate_charge": "Customer reports being charged more than once.",
                    "unauthorized_payment": "Customer reports an unknown or unauthorized payment.",
                    "payment_failure": "Payment failed or checkout is not working.",
                    "refund_request": "Customer requests a refund.",
                    "return_exchange": "Customer requests a return or exchange.",
                    "missing_parcel": "Customer reports a missing parcel.",
                    "delivery_delay": "Customer reports a delayed delivery.",
                    "tracking_request": "Customer asks about tracking.",
                    "shipping_address_change": "Customer requests a delivery or shipping address change.",
                    "product_defect": "Customer reports a damaged or defective product.",
                    "product_availability": "Customer asks about product availability.",
                    "product_information": "Customer asks about product details.",
                    "other": "The primary intent is unclear.",
                },
            },
            "priority": {
                "type": "choice",
                "instructions": (
                    "Assign ticket priority. Urgent means immediate "
                    "security, fraud or safety risk. High means serious "
                    "payment, refund or order problems. Medium means "
                    "normal issues requiring follow-up. Low means "
                    "routine information enquiries."
                ),
                "criteria": {
                    "urgent": "Immediate security, fraud or safety risk.",
                    "high": "Serious payment, refund or order problems.",
                    "medium": "Normal customer support follow-up.",
                    "low": "Routine information enquiries.",
                },
            },
            "needs_review": {
                "type": "noul",
                "instructions": ("Does this customer message require human review?"),
                "criteria": {
                    "true_description": (
                        "Payment disputes, refunds, damaged products, "
                        "unclear issues or serious complaints."
                    ),
                    "false_description": (
                        "Clear routine tracking and product information enquiries."
                    ),
                },
            },
        },
    )

    answers = result.answers

    category_answer = answers["category"]
    intent_answer = answers["intent"]
    priority_answer = answers["priority"]
    review_answer = answers["needs_review"]

    category_key = category_answer.choice
    intent_key = intent_answer.choice
    priority_key = priority_answer.choice

    category_confidence = float(category_answer.confidence)
    intent_confidence = float(intent_answer.confidence)
    priority_confidence = float(priority_answer.confidence)

    review_probability = float(review_answer.noul)
    review_confidence = float(review_answer.confidence)

    # ----------------------------------------------
    # VALIDATE MODEL OUTPUT
    # ----------------------------------------------

    if category_key not in CATEGORIES:
        category_key = "other_unclear"

    valid_intents = {
        "duplicate_charge",
        "unauthorized_payment",
        "payment_failure",
        "refund_request",
        "return_exchange",
        "missing_parcel",
        "delivery_delay",
        "tracking_request",
        "shipping_address_change",
        "product_defect",
        "product_availability",
        "product_information",
        "other",
    }

    if intent_key not in valid_intents:
        intent_key = "other"

    if priority_key not in PRIORITIES:
        priority_key = "medium"

    # ----------------------------------------------
    # CONFIDENCE CHECK
    # ----------------------------------------------

    if category_confidence < 0.70:
        category_key = "other_unclear"

    if intent_confidence < 0.65:
        intent_key = "other"

    if priority_confidence < 0.65:
        priority_key = "medium"

    # ----------------------------------------------
    # PRIORITY SAFETY RULES
    # ----------------------------------------------

    minimum_priority = {
        "unauthorized_payment": "urgent",
        "duplicate_charge": "high",
        "payment_failure": "high",
        "refund_request": "high",
        "product_defect": "high",
    }

    minimum = minimum_priority.get(intent_key)

    if minimum:

        if PRIORITIES[priority_key] < PRIORITIES[minimum]:
            priority_key = minimum

    # ----------------------------------------------
    # HUMAN REVIEW
    # ----------------------------------------------

    needs_review = (
        review_probability >= 0.50
        or review_confidence < 0.70
        or category_confidence < 0.70
        or intent_confidence < 0.65
        or priority_confidence < 0.65
        or priority_key in ("high", "urgent")
        or category_key in ("payment_checkout", "returns_refunds", "other_unclear")
    )

    # ----------------------------------------------
    # REASONS
    # ----------------------------------------------

    reasons = {
        "duplicate_charge": "Possible duplicate charge requires payment verification.",
        "unauthorized_payment": "Possible unauthorized payment requires immediate investigation.",
        "payment_failure": "Payment failure requires prompt investigation.",
        "refund_request": "Refund request requires human verification.",
        "missing_parcel": "Missing parcel requires shipping investigation.",
        "product_defect": "Damaged product requires human attention.",
    }

    priority_reason = reasons.get(
        intent_key,
        {
            "urgent": "Immediate attention is recommended.",
            "high": "This issue requires prompt support attention.",
            "medium": "This issue requires standard support follow-up.",
            "low": "This is a routine customer enquiry.",
        }[priority_key],
    )

    if category_key == "other_unclear":
        review_reason = "Message requires human clarification."

    elif not needs_review:
        review_reason = "Routine enquiry; no immediate review required."

    else:
        review_reason = "Human review recommended before taking action."

    return {
        "category": CATEGORIES[category_key],
        "category_confidence": category_confidence,
        "intent": intent_key,
        "intent_confidence": intent_confidence,
        "priority": priority_key,
        "priority_confidence": priority_confidence,
        "priority_reason": priority_reason,
        "needs_review": needs_review,
        "review_confidence": review_confidence,
        "review_probability": review_probability,
        "review_reason": review_reason,
        "classification_method": "gemini",
    }


# ==================================================
# 6. MAIN CLASSIFICATION FUNCTION
# ==================================================


def sort_support_message(message):

    if not message or not message.strip():
        raise ValueError("Customer message cannot be empty.")

    message = message.strip()

    # First use deterministic rules for clear issues.

    rule_result = classify_with_rules(message)

    if rule_result is not None:
        return rule_result

    # Use Gemini for messages that require AI understanding.

    return classify_with_gemini(message)


# ==================================================
# 7. TESTING
# ==================================================

if __name__ == "__main__":

    test_messages = [
        "My card was charged twice. I want a refund for the extra payment.",
        "My package has not arrived yet.",
        "I want to return this product.",
        "Is this product available in stock?",
        "Someone used my card without my permission.",
        "My payment failed during checkout.",
    ]

    print("\nAI HELP DESK - CLASSIFICATION TEST")
    print("=" * 55)

    for message in test_messages:

        print("\nCUSTOMER MESSAGE:")
        print(message)

        try:

            result = sort_support_message(message)

            print("\nANALYSIS:")

            for key, value in result.items():
                print(f"{key}: {value}")

        except Exception as error:

            print("\nCLASSIFICATION FAILED:")
            print(error)

        print("-" * 55)
