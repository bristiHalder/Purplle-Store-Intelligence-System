import asyncio
import json
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from .database import init_db
from .routes import events, analytics, anomalies
from .services.analytics_engine import AnalyticsEngine

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                pass

manager = ConnectionManager()


# Background task for sending live dashboard updates
async def dashboard_broadcaster():
    while True:
        try:
            if manager.active_connections:
                summary = AnalyticsEngine.get_dashboard_summary()
                await manager.broadcast(json.dumps({
                    "type": "dashboard_update",
                    "data": summary
                }))
        except Exception as e:
            print(f"Error in broadcaster: {e}")
        
        await asyncio.sleep(2) # Send updates every 2 seconds


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB on startup
    init_db()
    
    # Start background broadcaster
    task = asyncio.create_task(dashboard_broadcaster())
    
    yield
    
    # Shutdown
    task.cancel()


app = FastAPI(
    title="Purplle Store Intelligence API",
    description="API for CCTV-based store analytics",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(events.router)
app.include_router(analytics.router)
app.include_router(anomalies.router)


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.websocket("/ws/dashboard")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Send initial state immediately
        summary = AnalyticsEngine.get_dashboard_summary()
        await websocket.send_text(json.dumps({
            "type": "initial_state",
            "data": summary
        }))
        
        while True:
            # Just keep the connection alive
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
