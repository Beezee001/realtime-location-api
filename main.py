from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import json

from database import engine, Base, get_db, settings
from routers import auth, locations
from models import Location, User
from routers.auth import get_current_user


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Real-Time Location Tracking API",
    description="A production-quality FastAPI backend for real-time location tracking with PostgreSQL and WebSocket support",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(locations.router)


class ConnectionManager:
    """Manage WebSocket connections for real-time location updates."""

    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.user_connections: dict = {}

    async def connect(self, websocket: WebSocket, user_id: int):
        """Accept and store a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)
        if user_id not in self.user_connections:
            self.user_connections[user_id] = []
        self.user_connections[user_id].append(websocket)

    def disconnect(self, websocket: WebSocket, user_id: int):
        """Remove a WebSocket connection."""
        self.active_connections.remove(websocket)
        if user_id in self.user_connections:
            self.user_connections[user_id].remove(websocket)
            if not self.user_connections[user_id]:
                del self.user_connections[user_id]

    async def send_personal_message(self, message: str, websocket: WebSocket):
        """Send a message to a specific WebSocket connection."""
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        """Broadcast a message to all connected clients."""
        for connection in self.active_connections:
            await connection.send_text(message)

    async def send_to_user(self, message: str, user_id: int):
        """Send a message to all connections of a specific user."""
        if user_id in self.user_connections:
            for connection in self.user_connections[user_id]:
                await connection.send_text(message)


manager = ConnectionManager()


@app.get("/", tags=["root"])
def read_root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to Real-Time Location Tracking API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", tags=["health"])
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.websocket("/ws/locations/{token}")
async def websocket_location_endpoint(
    websocket: WebSocket,
    token: str,
    db: Session = Depends(get_db)
):
    """
    WebSocket endpoint for real-time location updates.

    Connect with: ws://localhost:8000/ws/locations/{your_jwt_token}

    Send location data as JSON:
    {
        "latitude": 37.7749,
        "longitude": -122.4194,
        "accuracy": 10.5,
        "altitude": 50.0,
        "heading": 180.0,
        "speed": 5.5
    }
    """
    try:
        user = await get_current_user(token=token, db=db)
        await manager.connect(websocket, user.id)

        await websocket.send_text(json.dumps({
            "type": "connection",
            "message": f"Connected as {user.username}",
            "user_id": user.id
        }))

        while True:
            data = await websocket.receive_text()
            try:
                location_data = json.loads(data)

                db_location = Location(
                    user_id=user.id,
                    latitude=location_data.get("latitude"),
                    longitude=location_data.get("longitude"),
                    accuracy=location_data.get("accuracy"),
                    altitude=location_data.get("altitude"),
                    heading=location_data.get("heading"),
                    speed=location_data.get("speed")
                )
                db.add(db_location)
                db.commit()
                db.refresh(db_location)

                response = {
                    "type": "location_update",
                    "message": "Location updated successfully",
                    "location": {
                        "id": db_location.id,
                        "latitude": db_location.latitude,
                        "longitude": db_location.longitude,
                        "accuracy": db_location.accuracy,
                        "altitude": db_location.altitude,
                        "heading": db_location.heading,
                        "speed": db_location.speed,
                        "timestamp": db_location.timestamp.isoformat()
                    }
                }

                await manager.send_to_user(json.dumps(response), user.id)

            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": "Invalid JSON format"
                }))
            except Exception as e:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": f"Error processing location: {str(e)}"
                }))

    except WebSocketDisconnect:
        manager.disconnect(websocket, user.id)
    except Exception as e:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        if websocket in manager.active_connections:
            manager.disconnect(websocket, user.id)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
