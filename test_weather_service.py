#!/usr/bin/env python3
"""
Test script for the Weather Service API

This script demonstrates how to use the weather service endpoints
and can be used to verify the OpenWeatherMap integration is working.
"""

import requests
import json
from datetime import datetime, timedelta

# API Configuration
BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health check endpoint"""
    print("🔍 Testing Health Check...")
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health Check Passed")
            print(f"   Database: {data.get('database')}")
            print(f"   OpenWeatherMap Configured: {data.get('openweathermap_configured')}")
            return True
        else:
            print(f"❌ Health Check Failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Health Check Error: {e}")
        return False

def test_weather_service():
    """Test the weather service with a sample polygon"""
    print("\n🌤️  Testing Weather Service...")
    
    # Sample polygon (San Francisco Bay Area)
    test_polygon = [
        {"latitude": 37.7749, "longitude": -122.4194},
        {"latitude": 37.8049, "longitude": -122.4194}, 
        {"latitude": 37.8049, "longitude": -122.3894},
        {"latitude": 37.7749, "longitude": -122.3894}
    ]
    
    try:
        response = requests.post(
            f"{BASE_URL}/test-weather",
            json=test_polygon,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get("success"):
                print("✅ Weather Service Test Passed")
                
                weather_data = data.get("data", {})
                center = weather_data.get("center_coordinates", {})
                summary = weather_data.get("weather_summary", {})
                sample = weather_data.get("sample_weather_point", {})
                
                print(f"   Center Location: {center.get('latitude'):.4f}, {center.get('longitude'):.4f}")
                print(f"   Average Cloud Cover: {summary.get('average_cloud_cover')}%")
                print(f"   Average Temperature: {summary.get('average_temperature')}°C")
                print(f"   Average Precipitation: {summary.get('average_precipitation')} mm")
                print(f"   Sensor Recommendation: {summary.get('sensor_recommendation')}")
                print(f"   Forecast Data Points: {weather_data.get('forecast_data_points')}")
                
                if sample.get('timestamp'):
                    print(f"   Sample Weather:")
                    print(f"      Time: {sample.get('timestamp')}")
                    print(f"      Temperature: {sample.get('temperature')}°C")
                    print(f"      Cloud Cover: {sample.get('cloud_cover')}%")
                    print(f"      Description: {sample.get('weather_description')}")
                
                return True
            else:
                print(f"❌ Weather Service Test Failed: {data.get('message')}")
                return False
        else:
            print(f"❌ Weather Service Test Failed: HTTP {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Weather Service Test Error: {e}")
        return False

def test_api_docs():
    """Test if API documentation is accessible"""
    print("\n📚 Testing API Documentation...")
    
    try:
        response = requests.get(f"{BASE_URL}/docs")
        
        if response.status_code == 200:
            print("✅ API Documentation accessible at /docs")
            return True
        else:
            print(f"❌ API Documentation not accessible: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ API Documentation Test Error: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("🧪 Weather Service API Tests")
    print("=" * 50)
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code != 200:
            print("❌ Server is not running or not accessible")
            print(f"   Please start the server with: python main.py")
            return
    except Exception:
        print("❌ Cannot connect to server")
        print(f"   Please start the server with: python main.py")
        print(f"   Make sure it's running on {BASE_URL}")
        return
    
    print("✅ Server is running")
    
    # Run tests
    tests_passed = 0
    total_tests = 3
    
    if test_health_check():
        tests_passed += 1
    
    if test_weather_service():
        tests_passed += 1
        
    if test_api_docs():
        tests_passed += 1
    
    # Summary
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Weather service is working correctly.")
        print(f"\n🌐 Access the API documentation at: {BASE_URL}/docs")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
        
        if tests_passed == 0:
            print("\n💡 Troubleshooting tips:")
            print("   1. Make sure your .env file has OPENWEATHERMAP_API_KEY set")
            print("   2. Check that the server is running with: python main.py")
            print("   3. Verify your internet connection for OpenWeatherMap API calls")

if __name__ == "__main__":
    main() 