# -*- coding: utf-8 -*-
"""لایه‌ی دیتابیسِ «روباهیو وصل شو» برای این ربات (روی همون Postgres، با SQLAlchemy)."""
import os
from datetime import datetime, timezone

from sqlalchemy import BigInteger, Column, DateTime, Integer, String, Text, create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()
_Session = sessionmaker()


def _now():
    return datetime.now(timezone.utc)


class GroupChat(Base):
    __tablename__ = "chats"            # همون جدول گروه‌های ربات
    chat_id = Column(BigInteger, primary_key=True, autoincrement=False)
    title = Column(Text)
    active = Column(Integer, nullable=False, default=1, server_default="1")


class User(Base):
    __tablename__ = "users"            # فقط خوندن
    user_id = Column(BigInteger, primary_key=True, autoincrement=False)
    name = Column(Text)
    username = Column(Text)


class ChatBridge(Base):
    __tablename__ = "chat_bridges"
    id = Column(Integer, primary_key=True)
    chat_id = Column(BigInteger, nullable=False, index=True)
    chat_title = Column(Text)
    requester_id = Column(BigInteger)
    partner_chat_id = Column(BigInteger, index=True)
    partner_title = Column(Text)
    partner_user_id = Column(BigInteger)
    status = Column(String(16), nullable=False, index=True)
    expires_at = Column(DateTime(timezone=True))
    connected_at = Column(DateTime(timezone=True))
    ends_at = Column(DateTime(timezone=True))
    ended_at = Column(DateTime(timezone=True))
    ended_by = Column(BigInteger)
    wait_message_id = Column(BigInteger)
    broadcast = Column(Text, default="")
    connect_msgs = Column(Text, default="")
    reporters = Column(Text, default="")


class ChatBridgeMessage(Base):
    __tablename__ = "chat_bridge_messages"
    id = Column(Integer, primary_key=True)
    bridge_id = Column(Integer, nullable=False, index=True)
    src_chat_id = Column(BigInteger)
    src_message_id = Column(BigInteger)
    dst_chat_id = Column(BigInteger, index=True)
    dst_message_id = Column(BigInteger)
    sender_id = Column(BigInteger)
    sender_name = Column(Text)
    kind = Column(String(16))
    text = Column(Text)
    reporters = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=_now, index=True)


class BridgeBan(Base):
    __tablename__ = "bridge_bans"
    user_id = Column(BigInteger, primary_key=True, autoincrement=False)
    banned_by = Column(BigInteger)
    expires_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=_now)


def get_session():
    return _Session()


def init_db():
    url = os.environ["DATABASE_URL"]
    for old in ("postgres://", "postgresql://"):
        if url.startswith(old):
            url = "postgresql+psycopg2://" + url[len(old):]
    engine = create_engine(url, pool_pre_ping=True, pool_size=3, max_overflow=5)
    with engine.begin() as c:
        c.execute(text("CREATE TABLE IF NOT EXISTS chats (chat_id BIGINT PRIMARY KEY, title TEXT)"))
        c.execute(text("ALTER TABLE chats ADD COLUMN IF NOT EXISTS active INTEGER NOT NULL DEFAULT 1"))
    Base.metadata.create_all(engine, tables=[ChatBridge.__table__, ChatBridgeMessage.__table__, BridgeBan.__table__])
    _Session.configure(bind=engine)
