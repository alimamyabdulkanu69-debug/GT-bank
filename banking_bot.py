from mistralai import Mistral

# Initialize Mistral AI client
client = Mistral(api_key="Z5xYkZ8kJjNfJCJVOJDLwXO27OJfaZi5")

def get_banking_response(user_message):
    """
    Get response from Mistral AI for banking queries
    """
    system_prompt = """You are a helpful banking assistant AI. You provide information about:
- Account management
- Money transfers
- Loan information
- Credit cards
- Savings accounts
- Investment products
- Transaction history
- Customer support services

Always be professional, helpful, and provide accurate banking information. 
If you don't know something, suggest the user contact their bank directly."""
    
    try:
        # Using streaming for real-time responses
        response = client.messages.stream(
            model="mistral-large-latest",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            max_tokens=1024,
            temperature=0.7
        )
        
        full_response = ""
        for chunk in response:
            if chunk.data.type == "content_block_delta":
                delta = chunk.data.delta
                if hasattr(delta, 'text'):
                    full_response += delta.text
        
        return full_response
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    # Test the banking bot
    test_query = "What are the benefits of opening a savings account?"
    print(f"User: {test_query}")
    print(f"Bot: {get_banking_response(test_query)}")
