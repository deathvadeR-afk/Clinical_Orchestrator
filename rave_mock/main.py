import os
import uuid
from typing import Dict, Any

from fastapi import FastAPI, HTTPException, Request

# In-memory storage for imported eCRF specs, keyed by import ID (UUID)
import_store: Dict[str, Any] = {}

app = FastAPI(title="RAVE Mock Service", description="Mock RAVE EDC Microservice for testing")

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "rave-mock"}

@app.post("/api/rave/import")
async def import_ecrf_spec(request: Request):
    # Generate a unique UUID for the import
    import_id = str(uuid.uuid4())
    # Parse the incoming JSON payload as eCRF spec
    ecrf_spec = await request.json()
    # Store the spec in memory keyed by the UUID
    import_store[import_id] = ecrf_spec
    return {"import_id": import_id}

@app.get("/api/rave/import/{import_id}")
async def get_imported_spec(import_id: str):
    if import_id not in import_store:
        raise HTTPException(status_code=404, detail="Import ID not found")
    return import_store[import_id]

if __name__ == "__main__":
    import uvicorn
    # Get port from environment variable, default to 8002
    port = int(os.getenv("RAVE_MOCK_PORT", 8002))
    uvicorn.run(app, host="0.0.0.0", port=port)
