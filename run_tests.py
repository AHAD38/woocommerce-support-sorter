
from gemini_client import sort_support_message


TEST_CASES = [
    # SHIPPING (6)
    {
        "id": 1,
        "message": "Can you tell me when my order will be shipped?",
        "category": "Shipping",
        "review": False
    },
    {
        "id": 2,
        "message": "My tracking link says the parcel is in transit. Is there an updated delivery date?",
        "category": "Shipping",
        "review": False
    },
    {
        "id": 3,
        "message": "The courier has not updated tracking since yesterday. Can you check the status?",
        "category": "Shipping",
        "review": False
    },
    {
        "id": 4,
        "message": "Where can I find the tracking number for my order?",
        "category": "Shipping",
        "review": False
    },
    {
        "id": 5,
        "message": "My package is scheduled to arrive tomorrow. Can you confirm the delivery window?",
        "category": "Shipping",
        "review": False
    },
    {
        "id": 6,
        "message": "Can I update my delivery instructions before the parcel is dispatched?",
        "category": "Shipping",
        "review": False
    },

    # RETURNS & REFUNDS (6)
    {
        "id": 7,
        "message": "The shoes are too small. I want to return them and get a refund.",
        "category": "Returns & Refunds",
        "review": True
    },
    {
        "id": 8,
        "message": "The item arrived damaged. Please arrange a refund.",
        "category": "Returns & Refunds",
        "review": True
    },
    {
        "id": 9,
        "message": "I received the wrong size and would like to exchange it.",
        "category": "Returns & Refunds",
        "review": True
    },
    {
        "id": 10,
        "message": "My refund has not appeared in my bank account yet.",
        "category": "Returns & Refunds",
        "review": True
    },
    {
        "id": 11,
        "message": "The product is unused. How can I return it for my money back?",
        "category": "Returns & Refunds",
        "review": True
    },
    {
        "id": 12,
        "message": "The item is defective. I would like a replacement or a refund.",
        "category": "Returns & Refunds",
        "review": True
    },

    # PAYMENT & CHECKOUT (6)
    {
        "id": 13,
        "message": "My card was charged twice for one order.",
        "category": "Payment & Checkout",
        "review": True
    },
    {
        "id": 14,
        "message": "I see two identical transactions for the same purchase.",
        "category": "Payment & Checkout",
        "review": True
    },
    {
        "id": 15,
        "message": "The checkout page froze, but I was charged twice.",
        "category": "Payment & Checkout",
        "review": True
    },
    {
        "id": 16,
        "message": "My bank statement shows a duplicate payment for this order.",
        "category": "Payment & Checkout",
        "review": True
    },
    {
        "id": 17,
        "message": "The amount charged is higher than the order total shown at checkout.",
        "category": "Payment & Checkout",
        "review": True
    },
    {
        "id": 18,
        "message": "I was charged twice, but I only received one order confirmation.",
        "category": "Payment & Checkout",
        "review": True
    },

    # PRODUCT QUESTIONS (6)
    {
        "id": 19,
        "message": "Is this jacket available in medium?",
        "category": "Product Question",
        "review": False
    },
    {
        "id": 20,
        "message": "What material is this backpack made from?",
        "category": "Product Question",
        "review": False
    },
    {
        "id": 21,
        "message": "Does this phone case come in blue?",
        "category": "Product Question",
        "review": False
    },
    {
        "id": 22,
        "message": "Can you tell me the dimensions of this table?",
        "category": "Product Question",
        "review": False
    },
    {
        "id": 23,
        "message": "Is this product compatible with an iPhone 15?",
        "category": "Product Question",
        "review": False
    },
    {
        "id": 24,
        "message": "Do you have this item in stock in size large?",
        "category": "Product Question",
        "review": False
    },

    # OTHER / UNCLEAR (6)
    {
        "id": 25,
        "message": "Please help me with my order.",
        "category": "Other / Unclear",
        "review": True
    },
    {
        "id": 26,
        "message": "Something is wrong. Can someone contact me?",
        "category": "Other / Unclear",
        "review": True
    },
    {
        "id": 27,
        "message": "I have an issue but I am not sure what happened.",
        "category": "Other / Unclear",
        "review": True
    },
    {
        "id": 28,
        "message": "This is not what I expected. What should I do?",
        "category": "Other / Unclear",
        "review": True
    },
    {
        "id": 29,
        "message": "Can you sort this out for me? I need help urgently.",
        "category": "Other / Unclear",
        "review": True
    },
    {
        "id": 30,
        "message": "My order never arrived and I was charged twice.",
        "category": "Payment & Checkout",
        "review": True
    }
]


def run_test_suite():

    total = len(TEST_CASES)

    category_correct = 0
    review_correct = 0
    api_errors = 0
    review_misses = []

    print("\n" + "=" * 60)
    print("WOOCOMMERCE SUPPORT SORTER")
    print("30-MESSAGE AI TEST SUITE")
    print("=" * 60)

    for test in TEST_CASES:

        print(f"\nRunning Test {test['id']}/30...")

        try:

            result = sort_support_message(test["message"])

            actual_category = result["category"]
            actual_review = result["needs_review"]

            category_pass = (
                actual_category == test["category"]
            )

            review_pass = (
                actual_review == test["review"]
            )

            if category_pass:
                category_correct += 1

            if review_pass:
                review_correct += 1

            if test["review"] and not actual_review:
                review_misses.append(test["id"])

            print(
                "Category:",
                "PASS" if category_pass else "FAIL"
            )

            print("Expected:", test["category"])
            print("Actual:", actual_category)

            print(
                "Human Review:",
                "PASS" if review_pass else "FAIL"
            )

            print(
                "Expected:",
                "Yes" if test["review"] else "No"
            )

            print(
                "Actual:",
                "Yes" if actual_review else "No"
            )

            print("-" * 40)

        except Exception as error:

            api_errors += 1

            print("API ERROR:", str(error))

    # Final results
    category_accuracy = (category_correct / total) * 100
    review_accuracy = (review_correct / total) * 100

    print("\n" + "=" * 60)
    print("FINAL TEST RESULTS")
    print("=" * 60)

    print(f"Total Messages: {total}")

    print(
        f"Correct Categories: {category_correct}/{total}"
    )

    print(
        f"Category Accuracy: {category_accuracy:.2f}%"
    )

    print(
        f"Correct Review Decisions: {review_correct}/{total}"
    )

    print(
        f"Review Accuracy: {review_accuracy:.2f}%"
    )

    print(f"API Errors: {api_errors}")

    print(
        "Required Review Flags:",
        "PASS" if not review_misses else "FAIL"
    )

    if review_misses:
        print("Missed Review Flags:", review_misses)

    print("\n" + "=" * 60)

    if (
        category_correct >= 27
        and not review_misses
        and api_errors == 0
    ):
        print("CORE TEST TARGET: PASSED")
    else:
        print("CORE TEST TARGET: NOT PASSED")

    print("=" * 60)


if __name__ == "__main__":
    run_test_suite()
