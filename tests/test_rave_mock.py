import uuid
import httpx

# Base URL for the running RAVE mock service
BASE_URL = "http://localhost:8002"


def test_health_check():
    response = httpx.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "rave-mock"}


def test_import_ecrf_returns_valid_uuid():
    # Sample eCRF specification payload
    sample_ecrf_spec = {
        "study_id": "STUDY-001",
        "form_name": "Demographics",
        "fields": [
            {"name": "SUBJID", "type": "text", "label": "Subject ID"},
            {"name": "AGE", "type": "number", "label": "Age"}
        ]
    }
    response = httpx.post(
        f"{BASE_URL}/api/rave/import",
        json=sample_ecrf_spec
    )
    assert response.status_code == 200
    data = response.json()
    assert "import_id" in data
    # Validate that import_id is a valid UUID
    try:
        uuid.UUID(data["import_id"], version=4)
    except ValueError:
        assert False, "import_id is not a valid UUID"


def test_get_imported_spec():
    # First, import a sample eCRF spec
    sample_ecrf_spec = {
        "study_id": "STUDY-002",
        "form_name": "Laboratory",
        "fields": [
            {"name": "GLUC", "type": "number", "label": "Glucose"}
        ]
    }
    import_response = httpx.post(
        f"{BASE_URL}/api/rave/import",
        json=sample_ecrf_spec
    )
    assert import_response.status_code == 200
    import_id = import_response.json()["import_id"]

    # Retrieve the imported spec
    get_response = httpx.get(f"{BASE_URL}/api/rave/import/{import_id}")
    assert get_response.status_code == 200
    assert get_response.json() == sample_ecrf_spec


def test_get_nonexistent_import_returns_404():
    # Generate a random UUID that doesn't exist in the store
    fake_import_id = str(uuid.uuid4())
    response = httpx.get(f"{BASE_URL}/api/rave/import/{fake_import_id}")
    assert response.status_code == 404
