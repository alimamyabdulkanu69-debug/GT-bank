import streamlit as st
from mistralai import Mistral

# Page configuration
st.set_page_config(
    page_title="Banking Bot - Powered by Mistral AI",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stChatMessage {
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .bot-message {
        background-color: #e3f2fd;
    }
    .user-message {
        background-color: #f3e5f5;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize Mistral AI client
@st.cache_resource
def get_mistral_client():
    return Mistral(api_key="Z5xYkZ8kJjNfJCJVOJDLwXO27OJfaZi5")

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Header
st.title("🏦 Banking Bot Assistant")
st.markdown("**Powered by Mistral AI Large Model**")
st.write("Get instant answers to your banking questions!")

# Sidebar with information
with st.sidebar:
    st.header("About This Bot")
    st.info("""
    This banking assistant can help with:
    - Account management
    - Money transfers & payments
    - Loan information
    - Credit cards & savings
    - Investment products
    - Transaction queries
    - General banking support
    """)
    
    st.divider()
    
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    st.divider()
    st.caption("Built with Streamlit & Mistral AI")

# Display chat history
st.subheader("Chat")
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_input = st.chat_input("Ask me about banking services...")

if user_input:
    # Add user message to history
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(user_input)
    
    # Get bot response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        try:
            client = get_mistral_client()
            
            system_prompt = """You are a professional banking assistant AI. You provide accurate information about:
- Account management and types
- Money transfers and payments
- Loan products and terms
- Credit cards and benefits
- Savings accounts and rates
- Investment products
- Transaction information
- Customer support services

Be professional, helpful, and accurate. If uncertain about specific details, recommend contacting the bank directly."""
            
            # Build messages list for API
            messages = [
                {"role": "system", "content": system_prompt}
            ]
            
            # Add conversation history (last 5 exchanges to avoid token limits)
            for msg in st.session_state.messages[-10:]:
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            # Stream response from Mistral AI
            full_response = ""
            
            with client.messages.stream(
                model="mistral-large-latest",
                messages=messages,
                max_tokens=1024,
                temperature=0.7
            ) as stream:
                for chunk in stream:
                    if chunk.data.type == "content_block_delta":
                        delta = chunk.data.delta
                        if hasattr(delta, 'text'):
                            full_response += delta.text
                            message_placeholder.markdown(full_response)
            
            # Add bot response to history
            st.session_state.messages.append({
                "role": "assistant",
                "content": full_response
            })
            
        except Exception as e:
            error_message = f"Sorry, I encountered an error: {str(e)}"
            message_placeholder.error(error_message)
            st.session_state.messages.append({
                "role": "assistant",
                "content": error_message
            })

# Footer
st.divider()
st.caption("💳 Banking Bot v1.0 | Powered by Mistral AI Large Model")
