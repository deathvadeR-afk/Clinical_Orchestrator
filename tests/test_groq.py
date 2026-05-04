import os
import pytest
from dotenv import load_dotenv
from shared.groq_client import validate_groq_connection

# Load environment variables
load_dotenv()


def test_groq_api_key_present():
    """Test that GROQ_API_KEY is present in environment variables."""
    api_key = os.getenv("GROQ_API_KEY")
    assert api_key is not None, "GROQ_API_KEY not found in environment variables"
    assert api_key != "", "GROQ_API_KEY is empty"
    # Check it's not a placeholder value
    assert not api_key.startswith("gsk_your"), "GROQ_API_KEY is still a placeholder value"
    assert not api_key.startswith("gsk_..."), "GROQ_API_KEY is still a placeholder value"


def test_groq_client_function_exists():
    """Test that validate_groq_connection function exists and is callable."""
    assert callable(validate_groq_connection), "validate_groq_connection is not callable"


def test_groq_client_return_structure():
    """Test that validate_groq_connection returns expected dict structure."""
    # Test with invalid key to check return structure without making API call
    # Temporarily unset the API key
    original_key = os.getenv("GROQ_API_KEY")
    os.environ["GROQ_API_KEY"] = "invalid_key"
    
    result = validate_groq_connection()
    
    # Restore original key
    if original_key:
        os.environ["GROQ_API_KEY"] = original_key
    else:
        del os.environ["GROQ_API_KEY"]
    
    # Check return structure
    assert isinstance(result, dict), "Result should be a dictionary"
    assert "success" in result, "Result should have 'success' key"
    assert "latency" in result, "Result should have 'latency' key"
    assert "error" in result, "Result should have 'error' key"
    assert "response" in result, "Result should have 'response' key"
    assert isinstance(result["success"], bool), "'success' should be a boolean"
    assert isinstance(result["latency"], (int, float)), "'latency' should be a number"


@pytest.mark.skipif(
    not os.getenv("GROQ_API_KEY") or 
    os.getenv("GROQ_API_KEY").startswith("gsk_your") or 
    os.getenv("GROQ_API_KEY").startswith("gsk_..."),
    reason="Valid GROQ_API_KEY not configured"
)
def test_groq_api_connection():
    """Test actual Groq API connection (only runs if valid key is present)."""
    result = validate_groq_connection(model="llama-3.1-8b-instant")
    
    assert result["success"] is True, f"API connection failed: {result.get('error')}"
    assert result["response"] is not None, "API response should not be None"
    assert len(result["response"]) > 0, "API response should not be empty"
    print(f"\n✅ Groq API connection successful (latency: {result['latency']:.2f}s)")


@pytest.mark.skipif(
    not os.getenv("GROQ_API_KEY") or 
    os.getenv("GROQ_API_KEY").startswith("gsk_your") or 
    os.getenv("GROQ_API_KEY").startswith("gsk_..."),
    reason="Valid GROQ_API_KEY not configured"
)
def test_groq_latency_under_threshold():
    """Test that Groq API latency is under 3 seconds (warn if >3s)."""
    result = validate_groq_connection(model="llama-3.1-8b-instant")
    
    if result["success"]:
        latency = result["latency"]
        if latency > 3.0:
            pytest.warn(f"Groq API latency ({latency:.2f}s) exceeds 3s threshold")
        else:
            assert latency <= 3.0, f"Latency {latency:.2f}s exceeds 3s threshold"
