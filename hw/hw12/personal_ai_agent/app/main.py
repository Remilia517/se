from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from .agent import Agent

app = FastAPI(title="Personal AI Agent API", version="1.0.0")
agent = None
STATIC_DIR = Path(__file__).resolve().parent / "static"

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    session_id: str = Field(default="web-default", min_length=1, max_length=100)

@app.on_event("startup")
def startup():
    global agent
    try:
        agent = Agent()
    except Exception:
        agent = None

@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")

@app.get("/api/health")
def health():
    return {"status": "ok", "agent_ready": agent is not None}

@app.post("/api/chat")
def chat(request: ChatRequest):
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent 尚未就緒。請檢查 .env 中的 OPENAI_API_KEY 與 OPENAI_MODEL，並重新啟動。")
    try:
        return agent.run(request.message, session_id=request.session_id)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
