# Real-Time Location Tracking API

A production-quality FastAPI backend for real-time location tracking with PostgreSQL, JWT authentication, and WebSocket support.

## Features

- **RESTful API** - Full CRUD operations for location data
- **Real-time Updates** - WebSocket support for live location streaming
- **JWT Authentication** - Secure user authentication and authorization
- **PostgreSQL Database** - Robust data persistence with SQLAlchemy ORM
- **Data Validation** - Pydantic schemas for request/response validation
- **API Documentation** - Auto-generated OpenAPI (Swagger) documentation
- **Production-Ready** - Proper error handling, CORS, and security configurations

## Tech Stack

- **FastAPI** - Modern, fast web framework for building APIs
- **PostgreSQL** - Advanced open-source relational database
- **SQLAlchemy** - SQL toolkit and ORM
- **Pydantic** - Data validation using Python type annotations
- **JWT** - JSON Web Tokens for secure authentication
- **WebSockets** - Real-time bidirectional communication
- **Uvicorn** - Lightning-fast ASGI server

## Project Structure

```
realtime-location-api/
├── main.py                 # FastAPI application and WebSocket handler
├── database.py             # Database configuration and session management
├── models.py               # SQLAlchemy database models
├── schemas.py              # Pydantic validation schemas
├── routers/
│   ├── auth.py            # Authentication endpoints (register, login)
│   └── locations.py       # Location CRUD endpoints
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
└── .gitignore             # Git ignore rules
```

## Installation

### Prerequisites

- Python 3.9+
- PostgreSQL 13+

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/realtime-location-api.git
cd realtime-location-api
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Create PostgreSQL database:
```sql
CREATE DATABASE location_tracker;
```

6. Update `.env` with your database credentials:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/location_tracker
SECRET_KEY=your-secret-key-here
```

## Running the Application

### Development Mode

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Or simply:
```bash
python main.py
```

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Login and get JWT token |
| GET | `/auth/me` | Get current user info |

### Locations

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/locations/` | Create a new location record |
| GET | `/locations/` | Get location history with pagination |
| GET | `/locations/latest` | Get the most recent location |
| GET | `/locations/{id}` | Get a specific location |
| PUT | `/locations/{id}` | Update a location |
| DELETE | `/locations/{id}` | Delete a location |

### WebSocket

| Endpoint | Description |
|----------|-------------|
| WS | `/ws/locations/{token}` | Real-time location updates |

## Usage Examples

### Register a User

```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "password": "securepassword123"
  }'
```

### Login

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=johndoe&password=securepassword123"
```

### Create Location

```bash
curl -X POST "http://localhost:8000/locations/" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 37.7749,
    "longitude": -122.4194,
    "accuracy": 10.5,
    "altitude": 50.0,
    "heading": 180.0,
    "speed": 5.5
  }'
```

### WebSocket Connection

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/locations/YOUR_JWT_TOKEN');

ws.onopen = () => {
  console.log('Connected to WebSocket');

  // Send location update
  ws.send(JSON.stringify({
    latitude: 37.7749,
    longitude: -122.4194,
    accuracy: 10.5,
    altitude: 50.0,
    heading: 180.0,
    speed: 5.5
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
};
```

## Database Schema

### Users Table
- `id` - Primary key
- `username` - Unique username
- `email` - Unique email address
- `hashed_password` - Bcrypt hashed password
- `is_active` - Account status
- `created_at` - Registration timestamp
- `updated_at` - Last update timestamp

### Locations Table
- `id` - Primary key
- `user_id` - Foreign key to users
- `latitude` - GPS latitude (-90 to 90)
- `longitude` - GPS longitude (-180 to 180)
- `accuracy` - Location accuracy in meters
- `altitude` - Altitude in meters
- `heading` - Direction of travel (0-360 degrees)
- `speed` - Speed in meters per second
- `timestamp` - Location capture time

## Security Features

- Password hashing with bcrypt
- JWT-based authentication
- Token expiration
- Protected endpoints with dependency injection
- CORS configuration
- SQL injection prevention via ORM
- Input validation with Pydantic

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black .
```

### Linting

```bash
flake8
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `SECRET_KEY` | JWT secret key | Required |
| `ALGORITHM` | JWT algorithm | HS256 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration time | 30 |

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Author

Your Name - [GitHub Profile](https://github.com/yourusername)

## Acknowledgments

- FastAPI documentation
- SQLAlchemy documentation
- PostgreSQL community
