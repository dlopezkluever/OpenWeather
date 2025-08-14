from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Tuple
from datetime import datetime
from enum import Enum


class SensorType(str, Enum):
    """Enum for sensor types"""
    optical = "optical"
    sar = "SAR"
    stereo = "stereo"


class PolygonCoordinate(BaseModel):
    """A single coordinate point (lat, lon)"""
    latitude: float = Field(..., ge=-90, le=90, description="Latitude in decimal degrees")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude in decimal degrees")


class PolygonRequest(BaseModel):
    """Base polygon request schema"""
    polygon: List[PolygonCoordinate] = Field(..., min_items=3, description="Polygon coordinates (minimum 3 points)")
    
    def get_coordinate_tuples(self) -> List[Tuple[float, float]]:
        """Convert polygon coordinates to list of tuples"""
        return [(coord.latitude, coord.longitude) for coord in self.polygon]


# Request Schemas
class SavedAOIRequest(PolygonRequest):
    """Request schema for creating a saved AOI"""
    email: EmailStr = Field(..., description="User email for notifications")
    trigger_criteria: Optional[str] = Field(None, description="Natural language trigger criteria")


class TaskingRequestCreate(PolygonRequest):
    """Request schema for creating a tasking request"""
    email: EmailStr = Field(..., description="User email for notifications")
    timeframe_start: datetime = Field(..., description="Start of the timeframe")
    timeframe_end: datetime = Field(..., description="End of the timeframe")
    sensor_type: Optional[SensorType] = Field(None, description="Sensor type for recommendations")


class TaskingRequestQuery(PolygonRequest):
    """Request schema for querying tasking request weather"""
    timeframe_start: datetime = Field(..., description="Start of the timeframe")
    timeframe_end: datetime = Field(..., description="End of the timeframe")
    sensor_type: SensorType = Field(..., description="Sensor type for recommendations")


class TimeframeUpdate(BaseModel):
    """Request schema for updating tasking request timeframe"""
    timeframe_start: datetime = Field(..., description="New start of the timeframe")
    timeframe_end: datetime = Field(..., description="New end of the timeframe")


# Response Schemas
class WeatherDataResponse(BaseModel):
    """Weather data response schema"""
    timestamp: datetime
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: float = Field(..., description="Humidity percentage")
    pressure: float = Field(..., description="Pressure in hPa")
    cloud_cover: float = Field(..., description="Cloud cover percentage (0-100)")
    precipitation: float = Field(..., description="Precipitation in mm")
    wind_speed: float = Field(..., description="Wind speed in m/s")
    wind_direction: float = Field(..., description="Wind direction in degrees")
    weather_description: str = Field(..., description="Weather description")
    visibility: Optional[float] = Field(None, description="Visibility in meters")


class OptimalDay(BaseModel):
    """Optimal day for imaging"""
    date: str = Field(..., description="Date in ISO format")
    cloud_cover: float = Field(..., description="Average cloud cover for the day")
    precipitation: float = Field(..., description="Average precipitation for the day")


class WeatherSummary(BaseModel):
    """Weather summary with recommendations"""
    average_cloud_cover: float = Field(..., description="Average cloud cover percentage")
    average_precipitation: float = Field(..., description="Average precipitation in mm")
    average_temperature: float = Field(..., description="Average temperature in Celsius")
    average_wind_speed: float = Field(..., description="Average wind speed in m/s")
    sensor_recommendation: str = Field(..., description="Sensor recommendation based on conditions")
    optimal_days: List[OptimalDay] = Field(..., description="List of optimal days for imaging")


class PolygonWeatherResponse(BaseModel):
    """Response schema for polygon weather data"""
    center_lat: float = Field(..., description="Center latitude of the polygon")
    center_lon: float = Field(..., description="Center longitude of the polygon")
    weather_data: List[WeatherDataResponse] = Field(..., description="Weather forecast data")
    summary: WeatherSummary = Field(..., description="Weather summary and recommendations")


class TaskingRequestResponse(BaseModel):
    """Response schema for tasking request weather analysis"""
    polygon_weather: PolygonWeatherResponse
    recommendation: str = Field(..., description="Overall recommendation for the tasking request")


class SavedAOIResponse(BaseModel):
    """Response schema for saved AOI"""
    id: int = Field(..., description="Saved AOI ID")
    polygon: str = Field(..., description="Polygon coordinates as JSON string")
    email: str = Field(..., description="User email")
    trigger_criteria: Optional[str] = Field(None, description="Trigger criteria")
    created_at: datetime = Field(..., description="Creation timestamp")
    is_active: bool = Field(..., description="Whether the AOI is active")


class TaskingRequestDBResponse(BaseModel):
    """Response schema for tasking request from database"""
    id: int = Field(..., description="Tasking request ID")
    polygon: str = Field(..., description="Polygon coordinates as JSON string")
    email: str = Field(..., description="User email")
    timeframe_start: datetime = Field(..., description="Start of the timeframe")
    timeframe_end: datetime = Field(..., description="End of the timeframe")
    sensor_type: Optional[str] = Field(None, description="Sensor type")
    created_at: datetime = Field(..., description="Creation timestamp")
    is_active: bool = Field(..., description="Whether the request is active")


class APIResponse(BaseModel):
    """Generic API response wrapper"""
    success: bool = Field(..., description="Whether the operation was successful")
    message: str = Field(..., description="Response message")
    data: Optional[dict] = Field(None, description="Response data") 