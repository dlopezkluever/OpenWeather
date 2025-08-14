# Weather Service API

A Python microservice built with FastAPI that provides weather forecasting data, historical data, and updates using OpenWeatherMap.

## Features

- Weather forecasting for Areas of Interest (AOI)
- Email notifications for weather updates
- Support for different sensor types (optical, SAR, stereo)
- Automatic sensor recommendations based on weather conditions
- SQLite database for storing AOIs and tasking requests

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── models.py          # Database models
│   └── database.py        # Database connection and setup
├── main.py                # FastAPI application entry point
├── requirements.txt       # Python dependencies
├── env.example           # Environment variables template
└── README.md             # This file
```

## Setup Instructions

### 1. Clone and Install Dependencies

```bash
# Navigate to project directory
cd Skyfi-OpenWeather

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

1. Copy `env.example` to `.env`:
   ```bash
   cp env.example .env
   ```

2. Get your OpenWeatherMap API key:
   - Visit [OpenWeatherMap API Keys](https://openweathermap.org/api)
   - Sign up for a free account
   - Generate an API key

3. Update `.env` file with your API key:
   ```env
   OPENWEATHERMAP_API_KEY=your_actual_api_key_here
   ```

### 3. Run the Application

```bash
# Start the FastAPI server
python main.py

# Or use uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Access the API

- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## Database

The application uses SQLite by default with two main tables:

### saved_aois
- Stores user-defined Areas of Interest
- Includes email addresses and trigger criteria
- Supports weekly notifications and custom triggers

### tasking_requests
- Stores tasking requests with timeframes
- Tracks sensor types and user preferences
- Manages notification schedules

## API Endpoints

| Method | Endpoint | Description | Status |
|--------|----------|-------------|--------|
| GET | `/` | Health check | ✅ Implemented |
| GET | `/health` | Detailed health check | ✅ Implemented |
| POST | `/saved-aoi` | Save AOI with email notifications | 🚧 Placeholder |
| DELETE | `/saved-aoi/{id}` | Delete saved AOI | 🚧 Placeholder |
| GET | `/tasking-request` | Get weather forecast for AOI | 🚧 Placeholder |
| POST | `/tasking-request` | Create tasking request | 🚧 Placeholder |
| PUT | `/tasking-request/{id}/timeframe` | Update timeframe | 🚧 Placeholder |

## Development Status

### ✅ Completed (1. Basic Setup)
- FastAPI project setup with uvicorn
- Basic project structure
- Database models and connection (SQLite)
- Environment configuration
- Main application with health checks
- API documentation setup

### 🚧 Next Steps (From Checklist)
1. Weather Data Integration (OpenWeatherMap)
2. Core API Routes Implementation  
3. Email Notifications
4. Documentation & Demo
5. Testing & Deployment

## Requirements

- Python 3.8+
- FastAPI
- SQLAlchemy
- OpenWeatherMap API Key

## Contributing

This project follows the development checklist in `Checklist Skyfi OpenWeather.md` and requirements from `PRD - Skyfi Weather Service Project.md`.

## License

[Add your license information here] 