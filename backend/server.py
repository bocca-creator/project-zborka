from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
from enum import Enum


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="CS2 Server Management API", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class GameMode(str, Enum):
    CLASSIC = "classic"
    DEFUSE = "defuse"
    GUNGAME = "gungame"
    SURF = "surf"
    ZOMBIE = "zombie"
    RACE = "race"
    CUSTOM = "custom"

class PlayerGroup(str, Enum):
    ADMIN = "admin"
    MODERATOR = "moderator"
    VIP = "vip"
    PLAYER = "player"

class MapType(str, Enum):
    STANDARD = "standard"
    CUSTOM = "custom"

# CS2 Server Models
class ServerConfig(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    max_players: int = Field(ge=1, le=64, default=16)
    password: Optional[str] = None
    rcon_password: str
    port: int = Field(ge=1024, le=65535, default=27015)
    tickrate: int = Field(ge=64, le=128, default=64)
    game_mode: GameMode = GameMode.CLASSIC
    friendly_fire: bool = False
    auto_balance: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ServerConfigCreate(BaseModel):
    name: str
    max_players: int = Field(ge=1, le=64, default=16)
    password: Optional[str] = None
    rcon_password: str
    port: int = Field(ge=1024, le=65535, default=27015)
    tickrate: int = Field(ge=64, le=128, default=64)
    game_mode: GameMode = GameMode.CLASSIC
    friendly_fire: bool = False
    auto_balance: bool = True

class ServerConfigUpdate(BaseModel):
    name: Optional[str] = None
    max_players: Optional[int] = Field(ge=1, le=64, default=None)
    password: Optional[str] = None
    rcon_password: Optional[str] = None
    port: Optional[int] = Field(ge=1024, le=65535, default=None)
    tickrate: Optional[int] = Field(ge=64, le=128, default=None)
    game_mode: Optional[GameMode] = None
    friendly_fire: Optional[bool] = None
    auto_balance: Optional[bool] = None

class Map(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    display_name: str
    map_type: MapType
    game_mode: GameMode
    file_path: Optional[str] = None
    workshop_id: Optional[str] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

class MapCreate(BaseModel):
    name: str
    display_name: str
    map_type: MapType
    game_mode: GameMode
    file_path: Optional[str] = None
    workshop_id: Optional[str] = None
    is_active: bool = True

class Plugin(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    display_name: str
    description: str
    category: str  # "anticheat", "moderation", "economy", "statistics", "chat", "gameplay"
    version: str
    is_enabled: bool = True
    config: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class PluginCreate(BaseModel):
    name: str
    display_name: str
    description: str
    category: str
    version: str
    is_enabled: bool = True
    config: Dict[str, Any] = Field(default_factory=dict)

class PluginUpdate(BaseModel):
    display_name: Optional[str] = None
    description: Optional[str] = None
    version: Optional[str] = None
    is_enabled: Optional[bool] = None
    config: Optional[Dict[str, Any]] = None

class PlayerPermission(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    group: PlayerGroup
    permissions: List[str]
    description: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PlayerPermissionCreate(BaseModel):
    group: PlayerGroup
    permissions: List[str]
    description: str

# CS2 Server Configuration API Routes
@api_router.get("/")
async def root():
    return {"message": "CS2 Server Management API", "version": "1.0.0"}

# Server Configuration Routes
@api_router.post("/server", response_model=ServerConfig)
async def create_server_config(config: ServerConfigCreate):
    server_dict = config.dict()
    server_obj = ServerConfig(**server_dict)
    result = await db.server_configs.insert_one(server_obj.dict())
    return server_obj

@api_router.get("/server", response_model=List[ServerConfig])
async def get_server_configs():
    configs = await db.server_configs.find().to_list(1000)
    return [ServerConfig(**config) for config in configs]

@api_router.get("/server/{config_id}", response_model=ServerConfig)
async def get_server_config(config_id: str):
    config = await db.server_configs.find_one({"id": config_id})
    if not config:
        raise HTTPException(status_code=404, detail="Server configuration not found")
    return ServerConfig(**config)

@api_router.put("/server/{config_id}", response_model=ServerConfig)
async def update_server_config(config_id: str, update_data: ServerConfigUpdate):
    update_dict = {k: v for k, v in update_data.dict().items() if v is not None}
    if not update_dict:
        raise HTTPException(status_code=400, detail="No update data provided")
    
    update_dict["updated_at"] = datetime.utcnow()
    
    result = await db.server_configs.update_one(
        {"id": config_id},
        {"$set": update_dict}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Server configuration not found")
    
    updated_config = await db.server_configs.find_one({"id": config_id})
    return ServerConfig(**updated_config)

@api_router.delete("/server/{config_id}")
async def delete_server_config(config_id: str):
    result = await db.server_configs.delete_one({"id": config_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Server configuration not found")
    return {"message": "Server configuration deleted successfully"}

# Maps Routes
@api_router.post("/maps", response_model=Map)
async def create_map(map_data: MapCreate):
    map_dict = map_data.dict()
    map_obj = Map(**map_dict)
    result = await db.maps.insert_one(map_obj.dict())
    return map_obj

@api_router.get("/maps", response_model=List[Map])
async def get_maps(game_mode: Optional[GameMode] = None, map_type: Optional[MapType] = None):
    filter_dict = {}
    if game_mode:
        filter_dict["game_mode"] = game_mode
    if map_type:
        filter_dict["map_type"] = map_type
    
    maps = await db.maps.find(filter_dict).to_list(1000)
    return [Map(**map_data) for map_data in maps]

@api_router.get("/maps/{map_id}", response_model=Map)
async def get_map(map_id: str):
    map_data = await db.maps.find_one({"id": map_id})
    if not map_data:
        raise HTTPException(status_code=404, detail="Map not found")
    return Map(**map_data)

@api_router.delete("/maps/{map_id}")
async def delete_map(map_id: str):
    result = await db.maps.delete_one({"id": map_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Map not found")
    return {"message": "Map deleted successfully"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
