"""
CampusNote AI — Vercel Demo RAG API

This is the lightweight serverless demo backend. It keeps the knowledge base in
version-controlled JSON, retrieves relevant passages with transparent lexical
ranking, then asks the configured LLM to answer using ONLY those passages.
It is deliberately independent from the original Chroma/SQLite backend so the
Vercel demo does not depend on writable local storage.
"""
from pathlib import Path
import json, os, re, uuid
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
KB_PATH = ROOT / "demo" / "knowledge_base.json"
with KB_PATH.open("r", encoding="utf-8") as f:
    KB = json.load(f)

app = FastAPI(title="CampusNote AI Demo API", version="2.0-demo")

STOPWORDS = {
    "the","a","an","and","or","to","of","in","on","for","is","are","was","were","be",
    "with","from","by","as","at","it","this","that","these","those","what","why","how","course","college","notes",
    "explain","define","describe","give","me","about","please","can","you","i","we","do"
}

def tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-zA-Z0-9]+", text.lower()) if len(t) > 1 and t not in STOPWORDS}

def score(question: str, entry: dict) -> float:
    q = tokens(question)
    body = tokens(" ".join([entry.get("subject",""), entry.get("unit",""), entry.get("topic",""), entry.get("text",""), " ".join(entry.get("keywords",[]))]))
    overlap = len(q & body)
    if not q: return 0.0
    base = overlap / len(q)
    q_norm = re.sub(r"\s+", " ", question.lower()).strip()
    phrase = entry.get("topic", "").lower()
    boost = 0.35 if phrase and phrase in q_norm else 0.0
    return min(1.0, base + boost)

def retrieve(question: str, subject_id: Optional[str]=None, unit_id: Optional[str]=None, top_k: int=5):
    candidates = []
    for entry in KB["entries"]:
        if subject_id and entry["subject_id"] != subject_id:
            continue
        if unit_id and entry["unit"].lower().replace(" ","-") != unit_id.lower():
            continue
        s = score(question, entry)
        q_tokens = tokens(question)
        phrase_match = entry.get("topic", "").lower() in question.lower()
        body_tokens = tokens(" ".join([entry.get("subject",""), entry.get("unit",""), entry.get("topic",""), entry.get("text",""), " ".join(entry.get("keywords",[]))]))
        overlap = len(q_tokens & body_tokens)
        if phrase_match or len(q_tokens) <= 1 or overlap >= 2:
            if s >= 0.10:
                candidates.append((s,entry))
    candidates.sort(key=lambda x:(x[0], x[1]["id"]), reverse=True)
    return candidates[:top_k]

class ChatRequest(BaseModel):
    question: str = Field(min_length=1)
    subject_id: Optional[str] = None
    unit_id: Optional[str] = None
    marks: Optional[int] = None

class ChatResponse(BaseModel):
    chat_id: str
    message_id: str
    answer: str
    question_type: str
    marks: Optional[int] = None
    sources: list[dict]
    grounded: bool
    retrieved_count: int
    ai_generated: bool

def detect_question_type(q: str) -> str:
    x=q.lower()
    if "difference" in x or "compare" in x: return "difference"
    if "algorithm" in x or "steps" in x: return "algorithm"
    if "define" in x or x.startswith("what is") or x.startswith("what are"): return "definition"
    if "example" in x: return "explanation"
    return "short_note"

def build_context(rows):
    return "\n\n".join(
        f"[S{i}] Subject: {e['subject']} | {e['unit']} | Topic: {e['topic']} | Page: {e['page']}\n{e['text']}"
        for i,(_,e) in enumerate(rows, start=1)
    )

def fallback_answer(question: str, rows, marks: Optional[int]):
    if not rows:
        return "I couldn't find this topic in the CampusNote AI demo knowledge base. Try choosing the relevant subject or asking about a topic covered in the demo notes."
    lead = rows[0][1]
    extra = [e for _,e in rows[1:3]]
    lines=[f"### {lead['topic']}", lead['text']]
    if extra:
        lines.append("\n**Related points**")
        for e in extra:
            lines.append(f"- **{e['topic']}:** {e['text']}")
    if marks:
        lines.append(f"\n*Demo format: structured for a {marks}-mark answer.*")
    return "\n".join(lines)

def anthropic_answer(question, rows, marks):
    key = os.getenv("LLM_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return None
    try:
        from anthropic import Anthropic
        client=Anthropic(api_key=key)
        model=os.getenv("LLM_MODEL", "claude-sonnet-4-6")
        context=build_context(rows)
        system=(
            "You are CampusNote AI, a college study assistant. Answer only from the supplied demo notes. "
            "Do not add facts that are not supported by the notes. If the notes are insufficient, say so. "
            "Write an exam-friendly answer with headings and bullets where useful. Never invent citations."
        )
        mark_hint=f"Target length/structure: {marks} marks." if marks else "Use a concise exam-ready structure."
        user=f"Question: {question}\n{mark_hint}\n\nRETRIEVED NOTES:\n{context}"
        resp=client.messages.create(model=model,max_tokens=int(os.getenv("LLM_MAX_TOKENS","900")),system=system,messages=[{"role":"user","content":user}])
        parts=[b.text for b in resp.content if getattr(b,'type',None)=='text']
        return "\n".join(parts).strip() or None
    except Exception:
        return None

@app.get("/api/health")
def health():
    return {"status":"ok","service":"CampusNote AI Demo","knowledge_entries":len(KB["entries"]),"subjects":len(KB["subjects"])}

@app.get("/api/auth/me")
def demo_me():
    return {"id":"demo-user","name":"College Demo Student","email":"demo@campusnote.ai","role":"student","semester":"4","department":"AI & Data Science"}

@app.post("/api/auth/login")
def demo_login():
    return {"access_token":"demo-token","role":"student","name":"College Demo Student"}

@app.post("/api/auth/register")
def demo_register():
    return {"access_token":"demo-token","role":"student","name":"College Demo Student"}

@app.get("/api/subjects")
def subjects():
    out=[]
    for s in KB["subjects"]:
        seen = set()
        units = []
        for u in s['units']:
            if u[0] in seen:
                continue
            seen.add(u[0])
            units.append({'id':u[0].lower().replace(' ','-'),'name':u[0]})
        out.append({**{k:s[k] for k in ['id','name','code','department','semester']},'units':units})
    return out

@app.get("/api/documents")
def documents():
    docs={e['document']:(e['subject'],e['code'],e['unit']) for e in KB['entries']}
    return [{"id":k,"filename":k,"subject_name":v[0],"status":"completed"} for k,v in docs.items()]

@app.get("/api/chats")
def chats():
    return []

@app.get("/api/bookmarks")
def bookmarks():
    return []

@app.post("/api/chat", response_model=ChatResponse)
def chat(payload: ChatRequest):
    rows=retrieve(payload.question,payload.subject_id,payload.unit_id,top_k=5)
    if not rows:
        return ChatResponse(chat_id=str(uuid.uuid4()),message_id=str(uuid.uuid4()),answer=fallback_answer(payload.question,rows,payload.marks),question_type=detect_question_type(payload.question),marks=payload.marks,sources=[],grounded=False,retrieved_count=0,ai_generated=False)
    generated=anthropic_answer(payload.question,rows,payload.marks)
    answer=generated or fallback_answer(payload.question,rows,payload.marks)
    sources=[]
    for relevance,e in rows:
        sources.append({"document":e["document"],"document_id":e["id"],"page":e["page"],"unit":e["unit"],"relevance":round(float(relevance),3),"excerpt":e["text"][:500]})
    return ChatResponse(chat_id=str(uuid.uuid4()),message_id=str(uuid.uuid4()),answer=answer,question_type=detect_question_type(payload.question),marks=payload.marks,sources=sources,grounded=True,retrieved_count=len(rows),ai_generated=bool(generated))
