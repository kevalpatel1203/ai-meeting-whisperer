import os, math
from typing import Dict, Any, List
from faster_whisper import WhisperModel
from pydub import AudioSegment

_MODEL_CACHE = {}

def _load_model(size: str = "base"):
    if size in _MODEL_CACHE:
        return _MODEL_CACHE[size]
    # compute_type='int8' for CPU friendliness
    model = WhisperModel(model_size_or_path=size, device="cpu", compute_type="int8")
    _MODEL_CACHE[size] = model
    return model

def _to_wav_mono_16k(path: str) -> str:
    audio = AudioSegment.from_file(path)
    audio = audio.set_channels(1).set_frame_rate(16000)
    out = path + ".wav"
    audio.export(out, format="wav")
    return out

def transcribe_audio_file(path: str, model_size: str = "base") -> Dict[str, Any]:
    wav = _to_wav_mono_16k(path)
    model = _load_model(model_size)
    segments, info = model.transcribe(wav, vad_filter=True, vad_parameters=dict(min_silence_duration_ms=500))
    transcript = []
    srt_segments: List[Dict[str, Any]] = []
    for i, seg in enumerate(segments):
        transcript.append(seg.text.strip())
        srt_segments.append({
            "id": i+1,
            "start": float(seg.start),
            "end": float(seg.end),
            "text": seg.text.strip()
        })
    os.remove(wav)
    return {
        "language": info.language,
        "duration": info.duration,
        "text": " ".join(transcript).strip(),
        "segments": srt_segments,
    }
