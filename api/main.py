from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from loguru import logger
from sqlmodel import SQLModel, Field, create_engine, Session, select
import os, time

from transcribe import transcribe_audio_file
from analyze import analyze_text

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./meeting.db")
engine = create_engine(DATABASE_URL)

app = FastAPI(title="AI Meeting Whisperer", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Meeting(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    transcript: str
    insights: str  # JSON string of analysis payload
    created_at: float = Field(default_factory=lambda: time.time())

class AnalyzeRequest(BaseModel):
    text: str
    meta: Optional[Dict[str, Any]] = None

@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)
    logger.info("DB ready")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        tmp_path = f"/tmp/{int(time.time()*1000)}_{file.filename}"
        with open(tmp_path, "wb") as f:
            f.write(contents)
        result = transcribe_audio_file(tmp_path)
        os.remove(tmp_path)
        return result
    except Exception as e:
        logger.exception(e)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    try:
        return analyze_text(req.text, req.meta or {})
    except Exception as e:
        logger.exception(e)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/meetings")
def list_meetings():
    with Session(engine) as session:
        rows = session.exec(select(Meeting).order_by(Meeting.created_at.desc())).all()
        return rows

@app.post("/meetings")
def save_meeting(item: Dict[str, Any]):
    with Session(engine) as session:
        m = Meeting(
            title=item.get("title", "Untitled Meeting"),
            transcript=item.get("transcript", ""),
            insights=item.get("insights", "{}"),
        )
        session.add(m)
        session.commit()
        session.refresh(m)
        return m
