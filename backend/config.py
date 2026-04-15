import os
import sys
from pathlib import Path


def _resolve_project_root() -> Path:
    """根据运行环境解析项目根目录。"""
    # 1) Tauri 桌面应用会设置此环境变量，指向可写的用户数据目录
    env_dir = os.getenv("APP_DATA_DIR")
    if env_dir:
        return Path(env_dir).resolve()

    # 2) PyInstaller onefile 打包后的临时解压目录
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS).resolve()

    # 3) 普通开发模式：backend/ 的父目录即项目根目录
    return Path(__file__).parent.parent.resolve()


PROJECT_ROOT = _resolve_project_root()

# Paths
DEFAULT_DATASET_PATH = PROJECT_ROOT / "DataEngineer.csv"
DB_DIR = PROJECT_ROOT / "data"
DB_PATH = DB_DIR / "jobs.duckdb"

# Ensure data directory exists
DB_DIR.mkdir(exist_ok=True)

# Service config
APP_VERSION = "0.1.0"
APP_NAME = "Job Analysis Backend"

# AI / Kimi config
KIMI_API_KEY_FILE = PROJECT_ROOT / "api_key.txt"
KIMI_BASE_URL = "https://api.moonshot.cn/v1"
KIMI_MODEL = "kimi-k2.5"
AI_REQUEST_TIMEOUT = 45
AI_MAX_TOKENS = 1024
