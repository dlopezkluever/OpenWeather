import os
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from app.database import init_db, get_db
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.weather_service import get_weather_service
from app.schemas import PolygonCoordinate, TaskingRequestQuery, PolygonWeatherResponse
from typing import List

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

@app.post("/test-weather", tags=["Testing"], response_model=dict)
async def test_weather_service(polygon: List[PolygonCoordinate]):
    """
    Test endpoint to verify OpenWeatherMap connection and weather service functionality.
    Provide a polygon to get weather data for that area.
    
    Example polygon (San Francisco Bay Area):
    [
        {"latitude": 37.7749, "longitude": -122.4194},
        {"latitude": 37.8049, "longitude": -122.4194},
        {"latitude": 37.8049, "longitude": -122.3894},
        {"latitude": 37.7749, "longitude": -122.3894}
    ]
    """
    try:
        # Convert to coordinate tuples
        coordinates = [(coord.latitude, coord.longitude) for coord in polygon]
        
        # Test weather service
        weather_service = get_weather_service()
        analysis = await weather_service.analyze_weather_for_tasking(
            polygon_coords=coordinates,
            sensor_type="optical",
            days=3
        )
        
        # Format response
        polygon_weather = analysis["polygon_weather"]
        summary = analysis["summary"]
        
        return {
            "success": True,
            "message": "Weather service test successful",
            "data": {
                "center_coordinates": {
                    "latitude": polygon_weather.center_lat,
                    "longitude": polygon_weather.center_lon
                },
                "weather_summary": {
                    "average_cloud_cover": round(summary["average_cloud_cover"], 2),
                    "average_precipitation": round(summary["average_precipitation"], 2),
                    "average_temperature": round(summary["average_temperature"], 2),
                    "average_wind_speed": round(summary["average_wind_speed"], 2),
                    "sensor_recommendation": summary["sensor_recommendation"],
                    "optimal_days_count": len(summary["optimal_days"])
                },
                "forecast_data_points": len(polygon_weather.area_weather_data),
                "sample_weather_point": {
                    "timestamp": polygon_weather.area_weather_data[0].timestamp if polygon_weather.area_weather_data else None,
                    "temperature": polygon_weather.area_weather_data[0].temperature if polygon_weather.area_weather_data else None,
                    "cloud_cover": polygon_weather.area_weather_data[0].cloud_cover if polygon_weather.area_weather_data else None,
                    "precipitation": polygon_weather.area_weather_data[0].precipitation if polygon_weather.area_weather_data else None,
                    "weather_description": polygon_weather.area_weather_data[0].weather_description if polygon_weather.area_weather_data else None
                }
            }
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid input: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Weather service error: {str(e)}")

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