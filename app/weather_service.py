import os
import requests
import json
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from pydantic import BaseModel
import asyncio
import aiohttp
from math import sqrt


class WeatherData(BaseModel):
    """Weather data structure for a single point/time"""
    timestamp: datetime
    temperature: float  # Celsius
    humidity: float  # Percentage
    pressure: float  # hPa
    cloud_cover: float  # Percentage (0-100)
    precipitation: float  # mm
    wind_speed: float  # m/s
    wind_direction: float  # degrees
    weather_description: str
    visibility: Optional[float] = None  # meters


class PolygonWeatherData(BaseModel):
    """Aggregated weather data for a polygon area"""
    center_lat: float
    center_lon: float
    area_weather_data: List[WeatherData]
    average_temperature: float
    average_cloud_cover: float
    average_precipitation: float
    average_wind_speed: float
    recommendation: Optional[str] = None


class WeatherService:
    """Service for interacting with OpenWeatherMap API"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENWEATHERMAP_API_KEY")
        if not self.api_key:
            raise ValueError("OPENWEATHERMAP_API_KEY environment variable is required")
        
        self.base_url = "http://api.openweathermap.org/data/2.5"
        self.forecast_url = "http://api.openweathermap.org/data/2.5/forecast"
        self.onecall_url = "http://api.openweathermap.org/data/3.0/onecall"
    
    def _calculate_polygon_center(self, polygon_coords: List[Tuple[float, float]]) -> Tuple[float, float]:
        """Calculate the center point of a polygon"""
        if not polygon_coords:
            raise ValueError("Polygon coordinates cannot be empty")
        
        lat_sum = sum(coord[0] for coord in polygon_coords)
        lon_sum = sum(coord[1] for coord in polygon_coords)
        count = len(polygon_coords)
        
        return (lat_sum / count, lon_sum / count)
    
    def _parse_weather_data(self, weather_response: Dict, timestamp: datetime) -> WeatherData:
        """Parse OpenWeatherMap response into WeatherData object"""
        main = weather_response.get("main", {})
        weather = weather_response.get("weather", [{}])[0]
        wind = weather_response.get("wind", {})
        clouds = weather_response.get("clouds", {})
        rain = weather_response.get("rain", {})
        snow = weather_response.get("snow", {})
        
        # Calculate total precipitation (rain + snow)
        precipitation = rain.get("3h", 0) + snow.get("3h", 0)
        
        return WeatherData(
            timestamp=timestamp,
            temperature=main.get("temp", 0),  # Already in Celsius due to units=metric
            humidity=main.get("humidity", 0),
            pressure=main.get("pressure", 0),
            cloud_cover=clouds.get("all", 0),
            precipitation=precipitation,
            wind_speed=wind.get("speed", 0),
            wind_direction=wind.get("deg", 0),
            weather_description=weather.get("description", ""),
            visibility=weather_response.get("visibility")
        )
    
    async def get_current_weather(self, lat: float, lon: float) -> WeatherData:
        """Get current weather for a specific location"""
        url = f"{self.base_url}/weather"
        params = {
            "lat": lat,
            "lon": lon,
            "appid": self.api_key,
            "units": "metric"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status != 200:
                    raise Exception(f"OpenWeatherMap API error: {response.status}")
                
                data = await response.json()
                return self._parse_weather_data(data, datetime.now())
    
    async def get_weather_forecast(self, lat: float, lon: float, days: int = 5) -> List[WeatherData]:
        """Get weather forecast for a specific location"""
        url = self.forecast_url
        params = {
            "lat": lat,
            "lon": lon,
            "appid": self.api_key,
            "units": "metric"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status != 200:
                    raise Exception(f"OpenWeatherMap API error: {response.status}")
                
                data = await response.json()
                forecasts = []
                
                for item in data.get("list", []):
                    timestamp = datetime.fromtimestamp(item["dt"])
                    weather_data = self._parse_weather_data(item, timestamp)
                    forecasts.append(weather_data)
                
                # Limit to requested number of days
                cutoff_time = datetime.now() + timedelta(days=days)
                return [f for f in forecasts if f.timestamp <= cutoff_time]
    
    def _generate_grid_points(self, polygon_coords: List[Tuple[float, float]], 
                            grid_size: int = 3) -> List[Tuple[float, float]]:
        """Generate a grid of points within the polygon for weather sampling"""
        if not polygon_coords:
            return []
        
        # Find bounding box
        min_lat = min(coord[0] for coord in polygon_coords)
        max_lat = max(coord[0] for coord in polygon_coords)
        min_lon = min(coord[1] for coord in polygon_coords)
        max_lon = max(coord[1] for coord in polygon_coords)
        
        # Generate grid points
        grid_points = []
        lat_step = (max_lat - min_lat) / (grid_size + 1)
        lon_step = (max_lon - min_lon) / (grid_size + 1)
        
        for i in range(1, grid_size + 1):
            for j in range(1, grid_size + 1):
                lat = min_lat + i * lat_step
                lon = min_lon + j * lon_step
                grid_points.append((lat, lon))
        
        return grid_points
    
    async def get_weather_for_polygon(self, polygon_coords: List[Tuple[float, float]], 
                                    days: int = 5) -> PolygonWeatherData:
        """Get weather forecast for a polygon area"""
        if not polygon_coords:
            raise ValueError("Polygon coordinates are required")
        
        # Calculate center point
        center_lat, center_lon = self._calculate_polygon_center(polygon_coords)
        
        # Generate sampling points within the polygon
        sampling_points = self._generate_grid_points(polygon_coords)
        
        # If no sampling points, use center
        if not sampling_points:
            sampling_points = [(center_lat, center_lon)]
        
        # Get weather data for all sampling points
        all_weather_data = []
        for lat, lon in sampling_points:
            try:
                weather_forecast = await self.get_weather_forecast(lat, lon, days)
                all_weather_data.extend(weather_forecast)
            except Exception as e:
                print(f"Warning: Failed to get weather for point ({lat}, {lon}): {e}")
                continue
        
        if not all_weather_data:
            raise Exception("Failed to retrieve weather data for any points in the polygon")
        
        # Calculate averages
        avg_temp = sum(w.temperature for w in all_weather_data) / len(all_weather_data)
        avg_cloud_cover = sum(w.cloud_cover for w in all_weather_data) / len(all_weather_data)
        avg_precipitation = sum(w.precipitation for w in all_weather_data) / len(all_weather_data)
        avg_wind_speed = sum(w.wind_speed for w in all_weather_data) / len(all_weather_data)
        
        return PolygonWeatherData(
            center_lat=center_lat,
            center_lon=center_lon,
            area_weather_data=all_weather_data,
            average_temperature=avg_temp,
            average_cloud_cover=avg_cloud_cover,
            average_precipitation=avg_precipitation,
            average_wind_speed=avg_wind_speed
        )
    
    def get_sensor_recommendation(self, cloud_cover: float, precipitation: float, 
                                sensor_type: str = "optical") -> str:
        """Generate sensor recommendations based on weather conditions"""
        recommendations = []
        
        if sensor_type.lower() == "optical":
            if cloud_cover > 80:
                recommendations.append(
                    "High cloud cover detected. Consider using SAR sensor instead of optical for better results."
                )
            elif cloud_cover > 50:
                recommendations.append(
                    "Moderate cloud cover. Optical imaging may be partially affected. Monitor conditions closely."
                )
            
            if precipitation > 5:
                recommendations.append(
                    "Heavy precipitation expected. SAR sensor recommended for reliable imaging."
                )
        
        elif sensor_type.lower() == "sar":
            if cloud_cover < 20 and precipitation < 1:
                recommendations.append(
                    "Clear conditions detected. Optical sensor may provide higher resolution imagery."
                )
        
        if not recommendations:
            recommendations.append(f"Weather conditions are suitable for {sensor_type} sensor.")
        
        return " ".join(recommendations)
    
    async def analyze_weather_for_tasking(self, polygon_coords: List[Tuple[float, float]], 
                                        sensor_type: str, days: int = 5) -> Dict:
        """Analyze weather conditions and provide tasking recommendations"""
        polygon_weather = await self.get_weather_for_polygon(polygon_coords, days)
        
        # Generate recommendation
        recommendation = self.get_sensor_recommendation(
            polygon_weather.average_cloud_cover,
            polygon_weather.average_precipitation,
            sensor_type
        )
        
        polygon_weather.recommendation = recommendation
        
        # Create analysis summary
        analysis = {
            "polygon_weather": polygon_weather,
            "summary": {
                "average_cloud_cover": polygon_weather.average_cloud_cover,
                "average_precipitation": polygon_weather.average_precipitation,
                "average_temperature": polygon_weather.average_temperature,
                "average_wind_speed": polygon_weather.average_wind_speed,
                "sensor_recommendation": recommendation,
                "optimal_days": []
            }
        }
        
        # Find optimal days (low cloud cover and precipitation)
        daily_conditions = {}
        for weather in polygon_weather.area_weather_data:
            date_key = weather.timestamp.date()
            if date_key not in daily_conditions:
                daily_conditions[date_key] = []
            daily_conditions[date_key].append(weather)
        
        for date, day_weather in daily_conditions.items():
            avg_clouds = sum(w.cloud_cover for w in day_weather) / len(day_weather)
            avg_precip = sum(w.precipitation for w in day_weather) / len(day_weather)
            
            if avg_clouds < 30 and avg_precip < 1:
                analysis["summary"]["optimal_days"].append({
                    "date": date.isoformat(),
                    "cloud_cover": avg_clouds,
                    "precipitation": avg_precip
                })
        
        return analysis


# Global weather service instance - only create if API key is available
weather_service = None

def get_weather_service():
    """Get weather service instance, creating it if needed"""
    global weather_service
    if weather_service is None:
        weather_service = WeatherService()
    return weather_service 