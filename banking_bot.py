import streamlit as st
import pandas as pd
from mistralai import Mistral
import json

# Page configuration
st.set_page_config(page_title="Banking Bot", layout="wide", initial_sidebar_state="expanded")

# Initialize Mistral client
api_key = "wCCxoz0TFWggsnciVVj4AsQVnjg75a5c"
client = Mistral(api_key=api_key)

# Load FAQ data
@st.cache_data
def load_faqs():
    df = pd.read_csv('hbdb_banking_faqs.csv')
    return df

# Create context from FAQs
@st.cache_data
def create_faq_context():
    df = load_faqs()
    context = "You are a helpful HBDB banking assistant. Here are the banking FAQs you can reference:\n\n"
    for idx, row in df.iterrows():
        context += f"Q: {row['Question']}\nA: {row['Answer']}\n\n"
    return context

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []

# Sidebar
with st.sidebar:
    st.title("📱 Banking Bot")
    st.markdown("---")
    st.write("**About this bot:**")
    st.info("This is an intelligent banking assistant powered by Mistral AI. It can answer questions about HBDB banking services using the FAQ database.")
    
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    st.write("**FAQs in Database:**")
    df = load_faqs()
    st.metric("Total FAQs", len(df))

# Main content
st.title("🏦 HBDB Banking Assistant")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_input = st.chat_input("Ask me anything about HBDB banking services...")

if user_input:
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    with st.chat_message("user"):
        st.markdown(user_input)
    
    # Get FAQ context
    faq_context = create_faq_context()
    
    # Prepare messages for API
    api_messages = [
        {
            "role": "system",
            "content": faq_context + "\nBe helpful, friendly, and provide accurate information about HBDB banking services. If you don't know the answer, please say so."
        }
    ]
    
    # Add conversation history
    for msg in st.session_state.messages[:-1]:  # Exclude the current user message
        api_messages.append({
            "role": msg["role"],
            "content": msg["content"]
        })
    
    api_messages.append({"role": "user", "content": user_input})
    
    # Get response from Mistral
    with st.chat_message("assistant"):
        with st.spinner("🤔 Thinking..."):
            try:
                response = client.chat.complete(
                    model="mistral-large-latest",
                    messages=api_messages,
                    temperature=0.7,
                    max_tokens=1024
                )
                
                assistant_message = response.choices[0].message.content
                st.markdown(assistant_message)
                
                # Add assistant response to history
                st.session_state.messages.append({"role": "assistant", "content": assistant_message})
                
            except Exception as e:
                st.error(f"⚠️ Error: {str(e)}")
                error_msg = f"Sorry, I encountered an error: {str(e)}"
                st.markdown(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Footer
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: gray; font-size: 0.8rem;">
    Powered by Mistral AI | HBDB Banking Assistant
    </div>
    """,
    unsafe_allow_html=True
)
