import os
import time
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


def validate_groq_connection(model: str = "llama-3.1-8b-instant") -> dict:
    """
    Validate Groq API connection by sending a test prompt.
    
    Args:
        model: Groq model to use for validation (default: llama-3.1-8b-instant)
    
    Returns:
        dict: Contains success status, latency, error message, and response content
    """
    api_key = os.getenv("GROQ_API_KEY")
    
    # Check if API key is properly set
    if not api_key or api_key.startswith("gsk_your") or api_key.startswith("gsk_..."):
        return {
            "success": False,
            "latency": 0.0,
            "error": "GROQ_API_KEY is not set or is a placeholder value",
            "response": None
        }
    
    try:
        client = Groq(api_key=api_key)
        start_time = time.time()
        
        # Send a simple test prompt
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": "Respond with 'Groq connection successful' if you receive this."}],
            model=model,
        )
        
        latency = time.time() - start_time
        response_content = chat_completion.choices[0].message.content
        
        return {
            "success": True,
            "latency": latency,
            "error": None,
            "response": response_content
        }
        
    except Exception as e:
        return {
            "success": False,
            "latency": 0.0,
            "error": str(e),
            "response": None
        }
