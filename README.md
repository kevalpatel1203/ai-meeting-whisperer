# AI Meeting Whisperer

Real-time(ish) meeting insight assistant: transcribe meetings, summarize key points, detect action items & decisions, and compute basic engagement metrics.

## Highlights
- **FastAPI** backend with `/transcribe` (audio file) and `/analyze` (raw text) endpoints
- **Lightweight NLP** (no LLMs required): RAKE for keyphrases, TextRank-style summarization (sumy), rule-based action/decision extraction
- **Engagement metrics**: speech/silence ratio; optional speaker diarization (pyannote) hook
- **Streamlit** frontend: upload audio or paste text, visualize insights, export Markdown notes
- **SQLite** persistence with SQLModel for meetings/notes
- **Docker** & **GitHub Actions CI**

> ⚠️ Notes: Real-time streaming (WebSocket) stubs are included but marked experimental to keep this starter reliable. File-upload flow is fully working.

## Quickstart (Local)
```bash
# 1) Python 3.10+ recommended
python -m venv .venv && source .venv/bin/activate

# 2) Backend
cd api
pip install -r requirements.txt
uvicorn main:app --reload

# 3) Frontend
cd ../frontend
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open: http://localhost:8501

## Docker (optional)
```bash
docker compose up --build
```

## API (FastAPI)
- `POST /transcribe` — form-data: `file` (audio: wav/mp3/m4a). Returns transcript + timestamps.
- `POST /analyze` — JSON: `{ "text": "...", "meta": {...} }`. Returns summary, keyphrases, actions, decisions, metrics.
- `GET /meetings` — list saved meetings
- `POST /meetings` — save a meeting record (transcript, insights)
- `GET /health` — healthcheck

## Tech decisions
- **STT**: `faster-whisper` for local transcription. Requires `ffmpeg` installed.
- **Summarization**: TextRank via `sumy` for deterministic, offline summarization.
- **Keyphrases**: `rake-nltk`
- **Persistence**: SQLite via SQLModel
- **Testing**: `pytest` smoke tests
- **Observability**: basic logging + timing

## Roadmap
- [ ] True real-time mic streaming via WebRTC (`streamlit-webrtc`) to FastAPI WebSockets
- [ ] Pyannote diarization for talk-time by speaker
- [ ] OAuth and multi-user tenancy
- [ ] Export to Notion/Slack/Jira
- [ ] Fine-tuned action item classifier

## License
MIT
