from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from typing import Optional
from pathlib import Path
import joblib
import os
from . import db as _db
from .auth import create_token, decode_token, hash_password, verify_password
from ml.emotion import detect_emotion

app = FastAPI(title="MailMind API")

BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_DIR = BASE_DIR / "ml" / "models"

vectorizer = None
classifier = None


class EmailIn(BaseModel):
    subject: Optional[str] = ""
    body: str
    tone: Optional[str] = "professional"
    category: Optional[str] = ""


class ClassifyOut(BaseModel):
    category: str
    priority: str
    confidence: float
    emotion: str
    emotion_confidence: float


class ReplyOut(BaseModel):
    reply: str


class RegisterIn(BaseModel):
    name: str
    email: str
    password: str


class LoginIn(BaseModel):
    email: str
    password: str


class AuthOut(BaseModel):
    token: str
    user: dict


def current_user(authorization: Optional[str]) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")
    payload = decode_token(authorization[7:])
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return payload


@app.on_event("startup")
def load_models():
    global vectorizer, classifier
    vpath = MODEL_DIR / "vectorizer.pkl"
    cpath = MODEL_DIR / "classifier.pkl"
    if vpath.exists() and cpath.exists():
        vectorizer = joblib.load(vpath)
        classifier = joblib.load(cpath)
    # initialize sqlite database for feedback
    try:
        _db.init_db()
    except Exception:
        pass


def simple_priority(text: str) -> str:
    t = text.lower()
    if any(k in t for k in ["urgent", "asap", "immediately"]):
        return "High"
    if any(k in t for k in ["schedule", "interview", "meeting", "due"]):
        return "High"
    if any(k in t for k in ["please", "request", "could you"]):
        return "Medium"
    return "Low"


def keyword_category(text: str) -> tuple[str, float] | None:
    lowered = text.lower()
    rules = [
        ("Interview", ("interview", "job offer", "hiring", "recruiter")),
        ("Finance", ("invoice", "bill", "payment", "paid", "refund", "receipt")),
        ("Promotion", ("discount", "sale", "offer", "promotion", "coupon", "% off")),
        ("Meeting", ("schedule", "meeting", "meet", "calendar", "sync", "appointment")),
    ]
    for category, keywords in rules:
        if any(keyword in lowered for keyword in keywords):
            return category, 0.92
    return None


@app.post("/classify-email", response_model=ClassifyOut)
def classify_email(email: EmailIn):
    text = (email.subject or "") + " \n " + email.body
    emotion, emotion_confidence = detect_emotion(text)
    rule_match = keyword_category(text)
    if rule_match is not None:
        category, confidence = rule_match
        return ClassifyOut(category=category, priority=simple_priority(text), confidence=confidence, emotion=emotion, emotion_confidence=emotion_confidence)
    if vectorizer is not None and classifier is not None:
        X = vectorizer.transform([text])
        pred = classifier.predict(X)[0]
        conf = 0.0
        try:
            probs = classifier.predict_proba(X)[0]
            conf = float(probs.max())
        except Exception:
            conf = 1.0
        priority = simple_priority(text)
        return ClassifyOut(category=pred, priority=priority, confidence=conf, emotion=emotion, emotion_confidence=emotion_confidence)
    # fallback rule-based
    if "interview" in text.lower():
        return ClassifyOut(category="Interview", priority="High", confidence=0.8, emotion=emotion, emotion_confidence=emotion_confidence)
    if "discount" in text.lower() or "offer" in text.lower():
        return ClassifyOut(category="Promotion", priority="Low", confidence=0.7, emotion=emotion, emotion_confidence=emotion_confidence)
    return ClassifyOut(category="Work", priority=simple_priority(text), confidence=0.6, emotion=emotion, emotion_confidence=emotion_confidence)


@app.post("/generate-reply", response_model=ReplyOut)
def generate_reply(email: EmailIn, category: Optional[str] = None):
    # import here so module can be edited without restarting uvicorn in dev
    from ml.reply_generator import generate_reply as _gen
    text = (email.subject or "") + "\n" + email.body
    emotion, _ = detect_emotion(text)
    reply = _gen(text, category=category or email.category or "", tone=email.tone or "professional", emotion=emotion)
    return ReplyOut(reply=reply)


@app.post("/auth/register", response_model=AuthOut)
def register(user: RegisterIn):
    if len(user.password) < 6:
        raise HTTPException(status_code=400, detail="Password must contain at least 6 characters")
    created = _db.create_user(user.name.strip(), user.email.strip(), hash_password(user.password))
    if created is None:
        raise HTTPException(status_code=409, detail="Email is already registered")
    return AuthOut(token=create_token(created["id"], created["email"]), user=created)


@app.post("/auth/login", response_model=AuthOut)
def login(user: LoginIn):
    found = _db.get_user_by_email(user.email.strip())
    if found is None or not verify_password(user.password, found["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    public_user = {"id": found["id"], "name": found["name"], "email": found["email"]}
    return AuthOut(token=create_token(found["id"], found["email"]), user=public_user)


@app.post("/emails", status_code=201)
def save_email(email: EmailIn, authorization: Optional[str] = Header(default=None)):
    user = current_user(authorization)
    email_id = _db.insert_email(int(user["sub"]), "", "", email.subject or "", email.body)
    return {"id": email_id, **email.model_dump(exclude={"tone", "category"})}


@app.get("/emails")
def get_emails(authorization: Optional[str] = Header(default=None)):
    user = current_user(authorization)
    return _db.list_emails(int(user["sub"]))


@app.post("/emails/analyze")
def analyze_email(email: EmailIn, authorization: Optional[str] = Header(default=None)):
    current_user(authorization)
    classification = classify_email(email)
    reply = generate_reply(email, category=classification.category)
    return {**classification.model_dump(), "reply": reply.reply}


class FeedbackIn(BaseModel):
    subject: Optional[str] = ""
    body: str
    category: Optional[str] = ""
    priority: Optional[str] = ""
    confidence: Optional[float] = 0.0
    reply: Optional[str] = ""
    thumbs: Optional[str] = ""


class FeedbackOut(BaseModel):
    id: int
    subject: Optional[str] = ""
    body: str
    category: Optional[str] = ""
    priority: Optional[str] = ""
    confidence: Optional[float] = 0.0
    reply: Optional[str] = ""
    thumbs: Optional[str] = ""
    created_at: Optional[str] = ""


@app.post('/feedback', response_model=FeedbackOut)
def post_feedback(f: FeedbackIn):
    try:
        rowid = _db.insert_feedback(f.subject or '', f.body, f.category or '', f.priority or '', f.confidence or 0.0, f.reply or '', f.thumbs or '')
        rows = _db.list_feedbacks(limit=1)
        if rows:
            r = rows[0]
            return FeedbackOut(**r)
    except Exception:
        return FeedbackOut(id=0, subject=f.subject, body=f.body, category=f.category, priority=f.priority, confidence=f.confidence, reply=f.reply, thumbs=f.thumbs, created_at="")


@app.get('/feedbacks')
def get_feedbacks(limit: int = 100):
    return _db.list_feedbacks(limit=limit)
