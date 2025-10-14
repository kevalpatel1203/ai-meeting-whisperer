FROM python:3.10-slim

# ffmpeg for audio processing
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
ENV HOST=0.0.0.0 PORT=8000 DATABASE_URL=sqlite:///./meeting.db
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
