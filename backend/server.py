from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import json
import zipfile
import tempfile
import shutil
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
from enum import Enum
import io


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="CS2 Server Builder API", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class GameMode(str, Enum):
    CLASSIC = "classic"
    COMPETITIVE = "competitive"
    CASUAL = "casual"
    GUNGAME = "gungame"
    DEATHMATCH = "deathmatch"
    SURF = "surf"
    ZOMBIE = "zombie"
    CUSTOM = "custom"

# CS2 Server Build Models
class BuildConfiguration(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    server_name: str
    max_players: int = Field(ge=1, le=64, default=16)
    password: Optional[str] = None
    rcon_password: str
    game_mode: GameMode = GameMode.COMPETITIVE
    tickrate: int = Field(ge=64, le=128, default=64)
    friendly_fire: bool = False
    auto_balance: bool = True
    
    # Plugin configurations
    plugins: Dict[str, Any] = Field(default_factory=dict)
    
    # Database settings
    database_config: Optional[Dict[str, str]] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)

class BuildConfigurationCreate(BaseModel):
    server_name: str
    max_players: int = Field(ge=1, le=64, default=16)
    password: Optional[str] = None
    rcon_password: str
    game_mode: GameMode = GameMode.COMPETITIVE
    tickrate: int = Field(ge=64, le=128, default=64)
    friendly_fire: bool = False
    auto_balance: bool = True
    plugins: Dict[str, Any] = Field(default_factory=dict)
    database_config: Optional[Dict[str, str]] = None

class PluginInfo(BaseModel):
    name: str
    display_name: str
    description: str
    category: str
    is_enabled: bool = True
    config_template: Dict[str, Any] = Field(default_factory=dict)
    requires_database: bool = False

# Available plugins information
AVAILABLE_PLUGINS = {
    "metamod": {
        "name": "metamod",
        "display_name": "Metamod:Source",
        "description": "Базовий фреймворк для плагінів Source движка",
        "category": "framework",
        "is_enabled": True,
        "requires_database": False,
        "config_template": {}
    },
    "counterstrikesharp": {
        "name": "counterstrikesharp", 
        "display_name": "CounterStrikeSharp",
        "description": "Сучасний API для розробки плагінів CS2",
        "category": "framework",
        "is_enabled": True,
        "requires_database": False,
        "config_template": {}
    },
    "iksadmin": {
        "name": "iksadmin",
        "display_name": "IksAdmin",
        "description": "Повнофункціональна система адміністрування",
        "category": "administration",
        "is_enabled": True,
        "requires_database": True,
        "config_template": {
            "Database": {
                "Host": "localhost",
                "Port": 3306,
                "User": "cs2_user",
                "Password": "your_password_here",
                "Name": "cs2_admin"
            },
            "Commands": ["kick", "ban", "mute", "gag", "slay"],
            "Immunity": {"Enable": True, "Mode": 1}
        }
    },
    "rankscore": {
        "name": "rankscore",
        "display_name": "RanksCore",
        "description": "Система рангів та статистики гравців",
        "category": "statistics",
        "is_enabled": True,
        "requires_database": True,
        "config_template": {
            "Database": {
                "Host": "localhost",
                "Port": 3306,
                "User": "cs2_user",
                "Password": "your_password_here", 
                "Name": "cs2_ranks"
            },
            "PointsSystem": {
                "KillPoints": 2,
                "DeathPoints": -1,
                "AssistPoints": 1
            }
        }
    },
    "vipcore": {
        "name": "vipcore",
        "display_name": "VIPCore",
        "description": "Гнучка VIP система з модулями",
        "category": "vip",
        "is_enabled": True,
        "requires_database": True,
        "config_template": {
            "Database": {
                "Host": "localhost", 
                "Port": 3306,
                "User": "cs2_user",
                "Password": "your_password_here",
                "Name": "cs2_vip"
            },
            "Groups": {
                "vip": {"Name": "VIP", "Features": ["vip_health", "vip_armor"]},
                "premium": {"Name": "Premium", "Features": ["vip_health", "vip_armor", "vip_respawn"]}
            }
        }
    },
    "weaponpaints": {
        "name": "weaponpaints",
        "display_name": "WeaponPaints",
        "description": "Система скінів зброї та агентів",
        "category": "skins",
        "is_enabled": True,
        "requires_database": True,
        "config_template": {
            "Database": {
                "Host": "localhost",
                "Port": 3306,
                "User": "cs2_user",
                "Password": "your_password_here",
                "Name": "cs2_skins"
            },
            "Website": {
                "Enable": True,
                "Url": "https://yoursite.com/skins"
            }
        }
    },
    "advertisement": {
        "name": "advertisement",
        "display_name": "Advertisement",
        "description": "Реклама та повідомлення в чаті",
        "category": "chat",
        "is_enabled": True,
        "requires_database": False,
        "config_template": {
            "Messages": [
                "Ласкаво просимо на наш сервер!",
                "Використовуйте !menu для головного меню"
            ],
            "Interval": 180
        }
    },
    "afkmanager": {
        "name": "afkmanager",
        "display_name": "AFK Manager",
        "description": "Автоматичне управління AFK гравцями",
        "category": "moderation",
        "is_enabled": True,
        "requires_database": False,
        "config_template": {
            "MaxAFKTime": 120,
            "WarningTime": 90,
            "KickAFK": True
        }
    }
}

# Build API Routes
@api_router.get("/")
async def root():
    return {"message": "CS2 Server Builder API", "version": "1.0.0"}

@api_router.get("/plugins", response_model=List[PluginInfo])
async def get_available_plugins():
    """Отримати список доступних плагінів"""
    return [PluginInfo(**plugin) for plugin in AVAILABLE_PLUGINS.values()]

@api_router.post("/build", response_model=BuildConfiguration)
async def create_build_config(config: BuildConfigurationCreate):
    """Створити конфігурацію збірки"""
    build_dict = config.dict()
    build_obj = BuildConfiguration(**build_dict)
    result = await db.build_configs.insert_one(build_obj.dict())
    return build_obj

@api_router.get("/build", response_model=List[BuildConfiguration])
async def get_build_configs():
    """Отримати список збережених конфігурацій"""
    configs = await db.build_configs.find().to_list(100)
    return [BuildConfiguration(**config) for config in configs]

@api_router.get("/build/{build_id}", response_model=BuildConfiguration)  
async def get_build_config(build_id: str):
    """Отримати конкретну конфігурацію збірки"""
    config = await db.build_configs.find_one({"id": build_id})
    if not config:
        raise HTTPException(status_code=404, detail="Build configuration not found")
    return BuildConfiguration(**config)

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
