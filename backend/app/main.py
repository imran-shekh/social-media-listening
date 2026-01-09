from fastapi.middleware.cors import CORSMiddleware
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
import urllib.parse
import feedparser
from app.x_listener import fetch_x_mentions
from app.constants import SUPPORTED_MENTION_PLATFORMS
from app.database import Base, SessionLocal, engine
from app.models import User, Keyword, TrackedAccount
from app.schemas import KeywordCreate, UserCreate, AccountCreate
from app.auth import create_access_token, hash_password, verify_password, get_current_user
from app.x_listener_playwright import fetch_x_mentions

app = FastAPI(title="Social Media Listening Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


# ---------------- DB ----------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------- AUTH ----------------
@app.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="User already exists")

    new_user = User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password),
    )
    db.add(new_user)
    db.commit()
    return {"message": "User registered successfully"}


from fastapi.security import OAuth2PasswordRequestForm

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(),
          db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user.email, "name": user.name})
    return {"access_token": token, "token_type": "bearer"}


# ---------------- ROOT ----------------
@app.get("/", response_class=HTMLResponse)
def root():
    return """
    <h2>Backend is running 🚀</h2>
    <p>Go to <a href="/docs">/docs</a></p>
    """


# ---------------- NEWS LISTENER ----------------
def fetch_news_mentions(keyword: str):
    safe_keyword = urllib.parse.quote(keyword)
    feed_url = f"https://news.google.com/rss/search?q={safe_keyword}"
    feed = feedparser.parse(feed_url)

    results = []
    for entry in feed.entries[:10]:
        results.append({
            "title": entry.get("title", ""),
            "source": entry.get("source", {}).get("title", "Google News"),
            "url": entry.get("link", ""),
            "published": entry.get("published", "N/A"),
        })
    return results


# ---------------- MENTIONS ----------------
@app.get("/mentions")
def get_mentions(
    keyword: str,
    user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    kw = db.query(Keyword).filter(
        Keyword.keyword == keyword,
        Keyword.user_email == user
    ).first()

    if not kw:
        return []

    # ✅ Google News (stable)
    if kw.platform == "Google News":
        return fetch_news_mentions(kw.keyword)

    # ⚠️ X (can be blocked)
    if kw.platform == "X":
        try:
            return fetch_x_mentions(kw.keyword)
        except Exception:
            return {
                "platform": "X",
                "status": "blocked",
                "message": "X is blocking automated access right now"
            }

    # 🚫 Any future platform
    return {
        "platform": kw.platform,
        "status": "unsupported",
        "message": f"{kw.platform} listening is not enabled yet"
    }


# ---------------- KEYWORDS ----------------
@app.post("/keywords")
def add_keyword(
    data: KeywordCreate,
    user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    kw = Keyword(
        keyword=data.keyword,
        platform=data.platform,
        user_email=user
    )
    db.add(kw)
    db.commit()
    return {"message": "Keyword added successfully"}


@app.get("/keywords")
def list_keywords(
    user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(Keyword).filter(Keyword.user_email == user).all()


@app.delete("/keywords/{id}")
def delete_keyword(
    id: int,
    user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    kw = db.query(Keyword).filter(
        Keyword.id == id,
        Keyword.user_email == user
    ).first()

    if not kw:
        raise HTTPException(status_code=404, detail="Keyword not found")

    db.delete(kw)
    db.commit()
    return {"message": "Keyword deleted"}


# ---------------- ACCOUNTS ----------------
@app.post("/accounts")
def add_account(
    data: AccountCreate,
    user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    acc = TrackedAccount(
        handle=data.handle,
        platform=data.platform,
        user_email=user
    )
    db.add(acc)
    db.commit()
    return {"message": "Account tracked"}


@app.get("/accounts")
def list_accounts(
    user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(TrackedAccount).filter(
        TrackedAccount.user_email == user
    ).all()


@app.delete("/accounts/{id}")
def delete_account(
    id: int,
    user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    acc = db.query(TrackedAccount).filter(
        TrackedAccount.id == id,
        TrackedAccount.user_email == user
    ).first()

    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")

    db.delete(acc)
    db.commit()
    return {"message": "Account deleted"}
