import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# 1. FAQ Data
questions = [
    "What is AI?",
    "What is Python?",
    "What is Machine Learning?",
    "What is Data Science?"
]

answers = [
    "AI is Artificial Intelligence.",
    "Python is a programming language.",
    "Machine Learning is a subset of AI that learns from data.",
    "Data Science is the field of extracting insights from data."
]

def get_response(user_input):
    all_questions = questions + [user_input]

    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(all_questions)

    similarity = cosine_similarity(vectors[-1], vectors[:-1])
    index = similarity.argmax()

    # Fallback safety: If similarity is too low, don't give a wrong answer
    if similarity[0][index] < 0.2:
        return "I'm sorry, I don't have an answer for that specific question. Can you please try rephrasing?"

    return answers[index]

# 2. Modern Chatbot UI Setup
st.set_page_config(page_title="FAQ Chatbot", page_icon="🤖")
st.title("🤖 CodeAlpha FAQ Chatbot")
st.write("Welcome! Ask me questions about AI, Python, Machine Learning, or Data Science.")

# 3. Handle Conversation History (Keeps logs from disappearing on refresh)
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! How can I help you today?"}
    ]

# Display all past messages from session state
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 4. Capture User Input via Floating Chat Input Bar
if user_input := st.chat_input("Type your question here..."):
    
    # Render and store user's message
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Calculate response
    response = get_response(user_input)
    
    # Render and store bot's response
    with st.chat_message("assistant"):
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})