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

@api_router.get("/build/{build_id}/download")
async def download_build(build_id: str):
    """Завантажити готову збірку сервера"""
    config = await db.build_configs.find_one({"id": build_id})
    if not config:
        raise HTTPException(status_code=404, detail="Build configuration not found")
    
    config_obj = BuildConfiguration(**config)
    
    # Create temporary directory for build
    with tempfile.TemporaryDirectory() as temp_dir:
        build_path = Path(temp_dir) / "cs2-server-build"
        
        # Copy base build structure
        base_build_path = Path("/app/cs2-server-build")
        shutil.copytree(base_build_path, build_path)
        
        # Generate server.cfg based on configuration
        await generate_server_config(build_path, config_obj)
        
        # Update plugin configurations
        await update_plugin_configs(build_path, config_obj)
        
        # Create zip archive
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for file_path in build_path.rglob('*'):
                if file_path.is_file():
                    arcname = file_path.relative_to(build_path)
                    zip_file.write(file_path, arcname)
        
        zip_buffer.seek(0)
        
        # Return zip file as streaming response
        return StreamingResponse(
            io.BytesIO(zip_buffer.read()),
            media_type="application/zip",
            headers={"Content-Disposition": f"attachment; filename=cs2-build-{config_obj.server_name}.zip"}
        )

async def generate_server_config(build_path: Path, config: BuildConfiguration):
    """Генерувати server.cfg на основі конфігурації"""
    server_cfg_path = build_path / "cfg" / "server.cfg"
    
    config_content = f"""// CS2 Server Configuration
// Generated by CS2 Server Builder
// Build ID: {config.id}

// Server Basic Settings
hostname "{config.server_name}"
sv_password "{config.password or ''}"
rcon_password "{config.rcon_password}"

// Network Settings
sv_maxrate 0
sv_minrate 30000
fps_max 400
sv_minupdaterate {config.tickrate}
sv_maxupdaterate {config.tickrate}

// Game Settings
mp_maxplayers {config.max_players}
mp_autoteambalance {1 if config.auto_balance else 0}
mp_limitteams 2
mp_friendlyfire {1 if config.friendly_fire else 0}
mp_tkpunish 1
mp_forcecamera 1
sv_alltalk 0
sv_full_alltalk 0

// Map Settings based on game mode
"""

    if config.game_mode == GameMode.COMPETITIVE:
        config_content += """mp_timelimit 0
mp_roundtime 1.92
mp_freezetime 15
mp_buy_time 20
mp_maxrounds 24
mp_overtime_maxrounds 6
exec gamemode_competitive.cfg
"""
    elif config.game_mode == GameMode.CASUAL:
        config_content += """mp_timelimit 0
mp_roundtime 3
mp_freezetime 15
mp_buy_time 90
mp_maxrounds 10
exec gamemode_casual.cfg
"""
    elif config.game_mode == GameMode.GUNGAME:
        config_content += """mp_timelimit 20
mp_roundtime 0
mp_freezetime 3
mp_buytime 0
exec gamemode_gungame.cfg
"""
    elif config.game_mode == GameMode.DEATHMATCH:
        config_content += """mp_timelimit 10
mp_roundtime 0
mp_freezetime 0
mp_buytime 0
exec gamemode_deathmatch.cfg
"""

    config_content += """
// Performance
sv_hibernate_when_empty 1
sv_hibernate_ms 5

// Logs
log on
sv_logbans 1
sv_logecho 1
sv_logfile 1
sv_log_onefile 0

// Anti-Cheat
sv_cheats 0
sv_consistency 1
sv_pure 1
"""

    with open(server_cfg_path, 'w', encoding='utf-8') as f:
        f.write(config_content)

async def update_plugin_configs(build_path: Path, config: BuildConfiguration):
    """Оновити конфігурації плагінів на основі налаштувань"""
    
    for plugin_name, plugin_config in config.plugins.items():
        if plugin_name in AVAILABLE_PLUGINS and plugin_config.get("enabled", True):
            plugin_info = AVAILABLE_PLUGINS[plugin_name]
            
            if plugin_name == "advertisement":
                await update_advertisement_config(build_path, plugin_config)
            elif plugin_name == "iksadmin":
                await update_admin_config(build_path, plugin_config, config.database_config)
            elif plugin_name == "rankscore":
                await update_ranks_config(build_path, plugin_config, config.database_config)
            elif plugin_name == "vipcore":
                await update_vip_config(build_path, plugin_config, config.database_config)
            elif plugin_name == "weaponpaints":
                await update_weaponpaints_config(build_path, plugin_config, config.database_config)

async def update_advertisement_config(build_path: Path, plugin_config: Dict):
    """Оновити конфігурацію Advertisement плагіну"""
    config_path = build_path / "addons" / "counterstrikesharp" / "configs" / "plugins" / "Advertisement" / "Advertisement.json"
    
    default_config = {
        "ConfigVersion": 1,
        "Prefix": "[{BLUE}Server{DEFAULT}]",
        "Messages": plugin_config.get("messages", [
            "Ласкаво просимо на наш CS2 сервер!",
            "Використовуйте {GREEN}!menu{DEFAULT} для відкриття головного меню"
        ]),
        "Interval": plugin_config.get("interval", 180),
        "RandomOrder": plugin_config.get("random_order", True),
        "ChatOnly": plugin_config.get("chat_only", False),
        "EnableCenter": plugin_config.get("enable_center", True),
        "CenterTime": plugin_config.get("center_time", 5)
    }
    
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(default_config, f, indent=2, ensure_ascii=False)

async def update_admin_config(build_path: Path, plugin_config: Dict, db_config: Optional[Dict]):
    """Оновити конфігурацію IksAdmin плагіну"""
    config_path = build_path / "addons" / "counterstrikesharp" / "plugins" / "IksAdmin" / "configs" / "core.json"
    
    database_config = db_config or {
        "Host": "localhost",
        "Port": 3306,
        "User": "cs2_user",
        "Password": "your_password_here",
        "Name": "cs2_admin"
    }
    
    admin_config = {
        "ConfigVersion": 1,
        "Database": {
            **database_config,
            "Prefix": "iks_"
        },
        "ServerId": 1,
        "Debug": False,
        "Prefix": "[{RED}Admin{DEFAULT}]",
        "Commands": plugin_config.get("commands", {
            "kick": ["kick", "k"],
            "ban": ["ban", "b"],
            "mute": ["mute", "m"],
            "slay": ["slay"],
            "noclip": ["noclip", "nc"]
        }),
        "Immunity": {
            "Enable": plugin_config.get("immunity_enable", True),
            "Mode": plugin_config.get("immunity_mode", 1)
        }
    }
    
    os.makedirs(config_path.parent, exist_ok=True)
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(admin_config, f, indent=2, ensure_ascii=False)

async def update_ranks_config(build_path: Path, plugin_config: Dict, db_config: Optional[Dict]):
    """Оновити конфігурацію RanksCore плагіну"""
    config_path = build_path / "addons" / "counterstrikesharp" / "configs" / "plugins" / "RanksCore" / "ranks.json"
    
    database_config = db_config or {
        "Host": "localhost", 
        "Port": 3306,
        "User": "cs2_user",
        "Password": "your_password_here",
        "Name": "cs2_ranks"
    }
    
    ranks_config = {
        "ConfigVersion": 1,
        "Database": {
            **database_config,
            "Prefix": "ranks_"
        },
        "Settings": plugin_config.get("settings", {
            "ShowRankInChat": True,
            "ShowRankOnKill": True,
            "MinPlayersForStats": 4
        }),
        "PointsSystem": plugin_config.get("points_system", {
            "KillPoints": 2,
            "DeathPoints": -1,
            "AssistPoints": 1,
            "HeadshotPoints": 1,
            "BombPlantPoints": 3,
            "BombDefusePoints": 3
        }),
        "Ranks": plugin_config.get("ranks", [
            {"Name": "Новачок", "MinPoints": 0, "Color": "{GRAY}"},
            {"Name": "Учень", "MinPoints": 50, "Color": "{LIGHTBLUE}"},
            {"Name": "Стрілець", "MinPoints": 150, "Color": "{BLUE}"},
            {"Name": "Боєць", "MinPoints": 300, "Color": "{GREEN}"},
            {"Name": "Ветеран", "MinPoints": 500, "Color": "{YELLOW}"}
        ])
    }
    
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(ranks_config, f, indent=2, ensure_ascii=False)

async def update_vip_config(build_path: Path, plugin_config: Dict, db_config: Optional[Dict]):
    """Оновити конфігурацію VIPCore плагіну"""
    config_path = build_path / "addons" / "counterstrikesharp" / "configs" / "plugins" / "VIPCore" / "vip_core.json"
    
    database_config = db_config or {
        "Host": "localhost",
        "Port": 3306,
        "User": "cs2_user", 
        "Password": "your_password_here",
        "Name": "cs2_vip"
    }
    
    vip_config = {
        "ConfigVersion": 1,
        "Database": {
            **database_config,
            "Prefix": "vip_"
        },
        "Settings": plugin_config.get("settings", {
            "ShowVipInChat": True,
            "VipChatPrefix": "[{GOLD}VIP{DEFAULT}]"
        }),
        "Groups": plugin_config.get("groups", {
            "vip": {
                "Name": "VIP",
                "Color": "{GOLD}",
                "Features": ["vip_health", "vip_armor"],
                "Values": {"Health": 110, "Armor": 100}
            }
        })
    }
    
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(vip_config, f, indent=2, ensure_ascii=False)

async def update_weaponpaints_config(build_path: Path, plugin_config: Dict, db_config: Optional[Dict]):
    """Оновити конфігурацію WeaponPaints плагіну"""
    config_path = build_path / "addons" / "counterstrikesharp" / "configs" / "plugins" / "WeaponPaints" / "WeaponPaints.json"
    
    database_config = db_config or {
        "Host": "localhost",
        "Port": 3306,
        "User": "cs2_user",
        "Password": "your_password_here",
        "Name": "cs2_skins"
    }
    
    weaponpaints_config = {
        "ConfigVersion": 1,
        "Database": {
            **database_config,
            "Prefix": "wp_"
        },
        "Website": plugin_config.get("website", {
            "Enable": True,
            "Url": "https://yoursite.com/skins"
        }),
        "Settings": plugin_config.get("settings", {
            "EnableKnifeSkins": True,
            "EnableGloveSkins": True,
            "EnableAgentSkins": True
        })
    }
    
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(weaponpaints_config, f, indent=2, ensure_ascii=False)

@api_router.get("/download-complete-build")
async def download_complete_build():
    """Завантажити повну готову збірку CS2 сервера"""
    build_path = Path("/app/cs2-server-build-complete.tar.gz")
    
    if not build_path.exists():
        raise HTTPException(status_code=404, detail="Build archive not found")
    
    return FileResponse(
        path=str(build_path),
        media_type="application/gzip",
        filename="cs2-server-build-complete.tar.gz"
    )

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
