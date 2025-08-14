#!/usr/bin/env python3
"""
Simple test to verify OpenWeatherMap API key is working
"""

import os
import requests
import asyncio
import aiohttp
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def test_openweathermap_api():
    """Test the OpenWeatherMap API directly"""
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    
    if not api_key:
        print("❌ OPENWEATHERMAP_API_KEY not found in environment variables")
        return False
    
    print(f"🔑 API Key found: {api_key[:8]}...")
    
    # Test with San Francisco coordinates
    lat, lon = 37.7749, -122.4194
    url = "http://api.openweathermap.org/data/2.5/weather"
    
    params = {
        "lat": lat,
        "lon": lon,
        "appid": api_key,
        "units": "metric"
    }
    
    try:
        print(f"🌐 Testing API call to: {url}")
        print(f"📍 Coordinates: {lat}, {lon}")
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                print(f"📊 HTTP Status: {response.status}")
                
                if response.status == 200:
                    data = await response.json()
                    
                    # Extract key weather data
                    main = data.get("main", {})
                    weather = data.get("weather", [{}])[0]
                    clouds = data.get("clouds", {})
                    
                    print("✅ API call successful!")
                    print(f"   Location: {data.get('name', 'Unknown')}")
                    print(f"   Temperature: {main.get('temp', 'N/A')}°C")
                    print(f"   Description: {weather.get('description', 'N/A')}")
                    print(f"   Cloud Cover: {clouds.get('all', 'N/A')}%")
                    print(f"   Humidity: {main.get('humidity', 'N/A')}%")
                    
                    return True
                else:
                    error_text = await response.text()
                    print(f"❌ API call failed: {response.status}")
                    print(f"   Error: {error_text}")
                    return False
                    
    except Exception as e:
        print(f"❌ Exception during API call: {e}")
        return False

def test_with_requests():
    """Test using requests library as backup"""
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    
    if not api_key:
        return False
    
    print("\n🔄 Testing with requests library...")
    
    lat, lon = 37.7749, -122.4194
    url = "http://api.openweathermap.org/data/2.5/weather"
    
    params = {
        "lat": lat,
        "lon": lon,
        "appid": api_key,
        "units": "metric"
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        print(f"📊 HTTP Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            main = data.get("main", {})
            weather = data.get("weather", [{}])[0]
            
            print("✅ Requests test successful!")
            print(f"   Temperature: {main.get('temp', 'N/A')}°C")
            print(f"   Description: {weather.get('description', 'N/A')}")
            
            return True
        else:
            print(f"❌ Requests test failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception with requests: {e}")
        return False

async def main():
    """Run tests"""
    print("=" * 50)
    print("🧪 OpenWeatherMap API Key Test")
    print("=" * 50)
    
    # Test with aiohttp (same as weather service)
    aiohttp_success = await test_openweathermap_api()
    
    # Test with requests as backup
    requests_success = test_with_requests()
    
    print("\n" + "=" * 50)
    print("📊 Test Results")
    print("=" * 50)
    
    if aiohttp_success and requests_success:
        print("🎉 All tests passed! OpenWeatherMap API is working correctly.")
    elif aiohttp_success or requests_success:
        print("⚠️  Partial success. Check the details above.")
    else:
        print("❌ All tests failed. Check your API key and internet connection.")
        print("\n💡 Troubleshooting:")
        print("   1. Verify your API key is correct in the .env file")
        print("   2. Check your internet connection")
        print("   3. Make sure your OpenWeatherMap account is active")

if __name__ == "__main__":
    asyncio.run(main()) 