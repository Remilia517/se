import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip()
DATABASE_PATH = Path(os.getenv("DATABASE_PATH", "./data/agent.db"))
WORKSPACE_PATH = Path(os.getenv("WORKSPACE_PATH", "./workspace"))
MAX_AGENT_TURNS = max(1, int(os.getenv("MAX_AGENT_TURNS", "8")))

if not DATABASE_PATH.is_absolute():
    DATABASE_PATH = ROOT_DIR / DATABASE_PATH
if not WORKSPACE_PATH.is_absolute():
    WORKSPACE_PATH = ROOT_DIR / WORKSPACE_PATH

DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
WORKSPACE_PATH.mkdir(parents=True, exist_ok=True)
