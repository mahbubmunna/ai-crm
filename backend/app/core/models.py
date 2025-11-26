from sqlalchemy import Column, String, Integer, DateTime, JSON, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
import datetime
Base = declarative_base()

class Organization(Base):
    __tablename__ = "organizations"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)

class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(Integer, primary_key=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    channel = Column(String)
    channel_id = Column(String)  # sender id
    status = Column(String, default="open")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    channel = Column(String)
    channel_message_id = Column(String)
    sender_id = Column(String)
    text = Column(String)
    metadata = Column(JSON)
    state = Column(String, default="incoming")
    received_at = Column(DateTime, default=datetime.datetime.utcnow)

class Outbox(Base):
    __tablename__ = "outbox"
    id = Column(Integer, primary_key=True)
    aggregate_type = Column(String)
    aggregate_id = Column(Integer)
    payload = Column(JSON)
    published = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    actor_type = Column(String)
    actor_id = Column(Integer, nullable=True)
    action_type = Column(String)
    payload = Column(JSON)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
