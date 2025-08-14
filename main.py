import os
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from app.database import init_db, get_db
from sqlalchemy.orm import Session
from sqlalchemy import text

# Load environment variables
load_dotenv()

# Initialize database
init_db()

# Create FastAPI app
app = FastAPI(
    title="Weather Service API",
    description="A microservice for weather forecasting data, historical data, and updates using OpenWeatherMap",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/", tags=["Health"])
async def root():
    """
    Health check endpoint to verify the API is running.
    """
    return {
        "message": "Weather Service API is running",
        "version": "1.0.0",
        "status": "healthy"
    }

@app.get("/health", tags=["Health"])
async def health_check(db: Session = Depends(get_db)):
    """
    Detailed health check including database connectivity.
    """
    try:
        # Test database connection
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    # Check for OpenWeatherMap API key
    api_key_configured = bool(os.getenv("OPENWEATHERMAP_API_KEY"))
    
    return {
        "status": "healthy",
        "database": db_status,
        "openweathermap_configured": api_key_configured,
        "environment": os.getenv("DEBUG", "False")
    }

# Placeholder routes (to be implemented in later steps)
@app.post("/saved-aoi", tags=["Saved AOI"])
async def create_saved_aoi():
    """
    POST /saved-aoi - Save an AOI polygon with email and trigger criteria.
    TODO: Implement in next phase of development.
    """
    raise HTTPException(status_code=501, detail="Endpoint not yet implemented")

@app.delete("/saved-aoi/{aoi_id}", tags=["Saved AOI"])
async def delete_saved_aoi(aoi_id: int):
    """
    DELETE /saved-aoi/<id> - Delete saved AOI and cancel notifications.
    TODO: Implement in next phase of development.
    """
    raise HTTPException(status_code=501, detail="Endpoint not yet implemented")

@app.get("/tasking-request", tags=["Tasking Request"])
async def get_tasking_request():
    """
    GET /tasking-request - Get weather forecast for AOI and timeframe.
    TODO: Implement in next phase of development.
    """
    raise HTTPException(status_code=501, detail="Endpoint not yet implemented")

@app.post("/tasking-request", tags=["Tasking Request"])
async def create_tasking_request():
    """
    POST /tasking-request - Create tasking request with notifications.
    TODO: Implement in next phase of development.
    """
    raise HTTPException(status_code=501, detail="Endpoint not yet implemented")

@app.put("/tasking-request/{request_id}/timeframe", tags=["Tasking Request"])
async def update_tasking_request_timeframe(request_id: int):
    """
    PUT /tasking-request/<id>/timeframe - Update tasking request timeframe.
    TODO: Implement in next phase of development.
    """
    raise HTTPException(status_code=501, detail="Endpoint not yet implemented")

if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    debug = os.getenv("DEBUG", "True").lower() == "true"
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug
    ) 