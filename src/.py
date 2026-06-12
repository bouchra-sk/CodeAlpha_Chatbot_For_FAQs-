import streamlit as st

#UI interface
st.set_page_config(page_title="FAQ Chatbot",page_icon="🤖")
st.title("🤖 FAQ Chatbot")
st.write("Welcome! Ask me anything about our products and services.")

if "messages"not in st.session_state:
    st.session_state.messages=[{"role":"assistant","content":"Hello! How can I help you today?"}]

# Display all past messages from session state
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
            
# Capture User Input via Floating Chat Input Bar
if user_input:=st.chat_input("type your question here"):
    #render and store user's message
    with st.chat_message("user"):
        st.markdown(user_input)
        st.session_state.messages.append({"role":"user","content":user_input})
        #calculate response
        response =get response(user_input)

        with st.chat_message('assistant'):
            st.markdown(response)
            st.session_state.messages.append({"role":"assistant","content":response})
