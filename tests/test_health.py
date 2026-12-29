from fastapi.testclient import TestClient  # Import the in-process HTTP test client

from app.main import app  # Import the FastAPI application under test

client = TestClient(app)  # Create a test client without starting a server

def test_health_returns_ok() -> None:  # pytest discovers functions starting with test_
    response = client.get("/health")  # Send a GET request to the health endpoint
    assert response.status_code == 200  # Health endpoint must return HTTP 200
    assert response.json() == {  # Health body must match the exact contract
        "status": "ok",  # Expected health status
        "service": "lead-scoring-api",  # Expected service name
        "version": "1.0.1",  # Expected API version
    }  # End the expected health response dictionary