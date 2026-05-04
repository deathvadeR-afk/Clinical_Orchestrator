import pytest  
from fastapi.testclient import TestClient  
  
from backend.main import app  
  
client = TestClient(app)  
  
def test_health_endpoint():  
    """Test that the health endpoint returns correct status and version."""  
    response = client.get("/health")  
    assert response.status_code == 200  
    assert response.json() == {"status": "ok", "version": "1.0"} 
