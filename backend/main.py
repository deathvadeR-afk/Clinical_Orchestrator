from fastapi import FastAPI  
  
app = FastAPI(title="DM Clinical Orchestrator", version="1.0")  
  
@app.get("/health")  
async def health_check():  
    """Health check endpoint returning status and version."""  
    return {"status": "ok", "version": "1.0"} 
