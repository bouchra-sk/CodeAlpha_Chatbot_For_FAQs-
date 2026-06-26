
import os

import requests
import streamlit as st

API_URL = os.environ.get("FAQ_API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="FAQ Chatbot", page_icon="💬", layout="centered")

st.title("💬 FAQ Chatbot")
st.caption(
    "Ask me anything about your account, billing, features, or technical support. "
    "I'll match your question to our knowledge base in real time."
)

# --- Sidebar: browse FAQs by category -----------------------------------
with st.sidebar:
    st.header("📚 Browse FAQs")
    try:
        categories = requests.get(f"{API_URL}/faqs/categories", timeout=5).json()
        selected_category = st.selectbox("Category", ["All"] + categories)

        params = {} if selected_category == "All" else {"category": selected_category}
        faqs = requests.get(f"{API_URL}/faqs", params=params, timeout=5).json()

        for faq in faqs:
            with st.expander(faq["question"]):
                st.write(faq["answer"])
                st.caption(f"Category: {faq['category']}")
    except requests.exceptions.ConnectionError:
        st.error("⚠️ Cannot reach the API. Make sure the FastAPI backend is running.")

# --- Chat state -----------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hi there! 👋 How can I help you today?",
        }
    ]

# --- Render chat history ---------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- Handle new input -------------------------------------------------------
if prompt := st.chat_input("Type your question here..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    f"{API_URL}/chat", json={"message": prompt}, timeout=10
                )
                response.raise_for_status()
                data = response.json()
                answer = data["answer"]

                if data["matched"]:
                    confidence_pct = round(data["confidence"] * 100, 1)
                    footer = f"\n\n*Matched: \"{data['matched_question']}\" ({confidence_pct}% confidence)*"
                else:
                    footer = ""

                full_response = answer + footer
            except requests.exceptions.ConnectionError:
                full_response = (
                    "⚠️ I can't reach the chatbot backend right now. "
                    "Please make sure the FastAPI server is running on "
                    f"`{API_URL}`."
                )
            except requests.exceptions.RequestException as exc:
                full_response = f"⚠️ Something went wrong: {exc}"

        st.markdown(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})