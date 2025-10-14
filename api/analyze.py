from typing import Dict, Any, List
from rake_nltk import Rake
from sumy.summarizers.text_rank import TextRankSummarizer
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
import nltk, re, math, statistics, time

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

ACTION_VERBS = set([
    "create","draft","implement","fix","ship","email","call","schedule",
    "prepare","design","review","deploy","migrate","document","investigate",
    "benchmark","optimize","refactor","update","follow","train","present"
])

DECISION_MARKERS = [
    "decided to","we will","let's","we'll","agreed that","concluded that",
    "finalize","go with","choose","pick","select"
]

def chunk_text(text: str, max_chars: int = 4000) -> List[str]:
    chunks = []
    cur = []
    total = 0
    for sent in re.split(r'(?<=[.!?])\s+', text):
        if total + len(sent) > max_chars and cur:
            chunks.append(" ".join(cur))
            cur = []
            total = 0
        cur.append(sent)
        total += len(sent)
    if cur:
        chunks.append(" ".join(cur))
    return chunks

def summarize(text: str, sentences: int = 5) -> str:
    parser = PlaintextParser.from_string(text, Tokenizer("english"))
    summarizer = TextRankSummarizer()
    sents = summarizer(parser.document, sentences)
    return " ".join([str(s) for s in sents])

def extract_keyphrases(text: str, top_k: int = 15) -> List[str]:
    rake = Rake(min_length=1, max_length=4)
    rake.extract_keywords_from_text(text)
    phrases = [p for p, score in rake.get_ranked_phrases_with_scores()]
    return [p for score, p in rake.get_ranked_phrases_with_scores()][:top_k]

def extract_action_items(text: str) -> List[str]:
    items = []
    lines = re.split(r'\n|(?<=[.!?])\s+', text)
    for line in lines:
        l = line.strip()
        if not l: continue
        tokens = re.findall(r"[A-Za-z']+", l.lower())
        if tokens and tokens[0] in ACTION_VERBS:
            items.append(l)
        elif re.search(r'\b(action|todo|follow up|assign)\b', l, re.I):
            items.append(l)
    return list(dict.fromkeys(items))[:20]

def extract_decisions(text: str) -> List[str]:
    lines = re.split(r'\n|(?<=[.!?])\s+', text)
    decs = []
    for line in lines:
        l = line.strip()
        for m in DECISION_MARKERS:
            if m in l.lower():
                decs.append(l)
                break
    return list(dict.fromkeys(decs))[:20]

def engagement_metrics(segments: List[Dict[str, float]] = None, text: str = "") -> Dict[str, Any]:
    # Placeholder: compute speech/silence ratio from segments when provided
    # Here, we approximate with speaking rate from text length.
    words = len(re.findall(r"\w+", text))
    minutes = max(1e-6, (words / 140.0))  # assume 140 wpm
    speaking_rate = words / minutes if minutes else 0
    # Engagement score 0-100: (balanced rate ~ 140 wpm), penalize extremes
    score = max(0, 100 - abs(speaking_rate - 140) * 0.25)
    return {
        "approx_words": words,
        "approx_minutes": round(minutes, 2),
        "speaking_rate_wpm": round(speaking_rate, 1),
        "engagement_score": round(score, 1)
    }

def analyze_text(text: str, meta: Dict[str, Any]) -> Dict[str, Any]:
    text = re.sub(r'\s+', ' ', text).strip()
    chunks = chunk_text(text)
    summs = [summarize(c, sentences=max(3, min(6, len(c)//250))) for c in chunks]
    summary = " ".join(summs)
    keyphrases = extract_keyphrases(text, top_k=15)
    actions = extract_action_items(text)
    decisions = extract_decisions(text)
    metrics = engagement_metrics(text=text)

    return {
        "summary": summary,
        "keyphrases": keyphrases,
        "action_items": actions,
        "decisions": decisions,
        "metrics": metrics,
        "meta": meta,
        "generated_at": time.time()
    }
