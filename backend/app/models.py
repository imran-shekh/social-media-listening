from sqlalchemy import Column, ForeignKey, Integer, String, Boolean, DateTime
from app.database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False) 
    email = Column(String, unique=True, index=True)
    password = Column(String)

class Keyword(Base):
    __tablename__ = "keywords"
    id = Column(Integer, primary_key=True)
    keyword = Column(String)
    platform = Column(String)
    user_email = Column(String, nullable=False)

class TrackedAccount(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True)
    handle = Column(String)
    platform = Column(String)
    alert_enabled = Column(Boolean, default=True)
    user_email = Column(String, index=True)

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True)
    message = Column(String)
    url = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class Mention(Base):
    __tablename__ = "mentions"

    id = Column(Integer, primary_key=True)
    keyword = Column(String)
    title = Column(String)
    source = Column(String)
    url = Column(String)
    published_at = Column(String)
    user_email = Column(String)
