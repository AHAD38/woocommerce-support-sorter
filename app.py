
import streamlit as st
from gemini_client import sort_support_message

# Page configuration
st.set_page_config(
    page_title="WooCommerce Support Sorter",
    page_icon="🛒",
    layout="wide"
)

# Application heading
st.title("🛒 WooCommerce Support Sorter")

st.write(
    "AI-powered customer support message classification."
)

st.divider()

# Message input
st.subheader("Customer Message")

message = st.text_area(
    "Paste customer message",
    placeholder="Example: My card was charged twice. Please check my payment.",
    height=150
)

# Sort button
if st.button("✨ Sort Message", type="primary"):

    if not message.strip():

        st.warning("Please enter a customer message.")

    else:

        try:
            with st.spinner("Gemini AI is analyzing your message..."):

                result = sort_support_message(message)

            st.success("Message classified successfully!")

            st.divider()

            st.subheader("AI Classification Result")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    label="Suggested Category",
                    value=result["category"]
                )

                st.caption(
                    f'Confidence: {result["category_confidence"]:.2%}'
                )

            with col2:
                review_status = (
                    "Yes" if result["needs_review"] else "No"
                )

                st.metric(
                    label="Needs Human Review",
                    value=review_status
                )

                st.caption(
                    f'Review confidence: {result["review_confidence"]:.2%}'
                )

            st.divider()

            if result["needs_review"]:
                st.warning(
                    "Human review is recommended before taking action."
                )
            else:
                st.success(
                    "This message does not currently require human review."
                )

        except ValueError as error:

            st.warning(str(error))

        except Exception as error:

            st.error(
                "Unable to classify the message. Please try again."
            )

            with st.expander("Technical error details"):
                st.code(str(error))
