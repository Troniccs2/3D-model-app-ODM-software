# app/paths.py
from pathlib import Path

# --- Project roots ---
PROJECT_ROOT = Path(__file__).resolve().parents[1]   # .../PRJ380
APP_DIR       = PROJECT_ROOT / "app"

# --- App resources ---
ASSETS_DIR    = APP_DIR / "assets"
BG_DIR        = ASSETS_DIR / "background_images"
TOOLS_DIR     = APP_DIR / "tools"
UI_DIR        = APP_DIR / "ui"
ODM_DIR       = APP_DIR / "odm"

# --- Data locations (project root) ---
DATASETS_DIR  = PROJECT_ROOT / "datasets"        # <scene>/{images,odm_outputs,qgis}
VIDEOS_DIR    = PROJECT_ROOT / "input_videos"    # raw videos
EXPORTS_DIR   = PROJECT_ROOT / "exports"         # reports, PDFs
LOGS_DIR      = PROJECT_ROOT / "logs"            # runtime logs
PROFILES_DIR  = PROJECT_ROOT / "profiles"        # <user_id>_avatar.png
DB_PATH       = PROJECT_ROOT / "DatabaseFiles" / "app.db"

# Ensure critical dirs exist (safe if they already exist)
for p in (DATASETS_DIR, VIDEOS_DIR, EXPORTS_DIR, LOGS_DIR, PROFILES_DIR):
    p.mkdir(parents=True, exist_ok=True)
