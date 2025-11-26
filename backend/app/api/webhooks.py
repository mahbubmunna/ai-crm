from fastapi import APIRouter, Request, HTTPException
from app.core.config import settings
from app.core.db import SessionLocal
from app.core.models import Message, Conversation
from app.core.normalizer import normalize_facebook, normalize_whatsapp, normalize_tiktok
from app.services.queue_service import enqueue_message_processing
import logging

router = APIRouter()
logger = logging.getLogger("uvicorn.error")

@router.post("/webhook/facebook")
async def fb_webhook(req: Request):
    body = await req.json()
    # loop over entries and messaging objects
    for entry in body.get("entry", []):
        for messaging in entry.get("messaging", []):
            norm = normalize_facebook(messaging)
            if not norm:
                continue
            msg_id = persist_and_enqueue(norm)
            logger.debug("Normalized FB message persisted id=%s", msg_id)
    return {"status": "ok"}

@router.post("/webhook/whatsapp")
async def wa_webhook(req: Request):
    body = await req.json()
    # WhatsApp webhook shape varies: iterate if needed
    norm = normalize_whatsapp(body)
    if norm:
        msg_id = persist_and_enqueue(norm)
        return {"status": "ok", "message_id": msg_id}
    return {"status": "no_message"}

@router.post("/webhook/tiktok")
async def tiktok_webhook(req: Request):
    body = await req.json()
    norm = normalize_tiktok(body)
    if norm:
        msg_id = persist_and_enqueue(norm)
        return {"status": "ok", "message_id": msg_id}
    return {"status": "no_message"}


def persist_and_enqueue(norm: dict):
    """
    Persist normalized object into messages table and enqueue for async processing.
    Returns DB message id.
    """
    db = SessionLocal()
    try:
        # find or create conversation
        conv = db.query(Conversation).filter_by(
            channel=norm["channel"], channel_id=norm["sender_id"]
        ).first()
        if not conv:
            conv = Conversation(organization_id=1, channel=norm["channel"], channel_id=norm["sender_id"])
            db.add(conv)
            db.commit()
            db.refresh(conv)

        # Insert message with dedupe on channel+channel_message_id
        existing = db.query(Message).filter_by(
            channel=norm["channel"], channel_message_id=norm["channel_message_id"]
        ).first()
        if existing:
            return existing.id

        m = Message(
            conversation_id=conv.id,
            channel=norm["channel"],
            channel_message_id=norm["channel_message_id"],
            sender_id=norm["sender_id"],
            text=norm.get("text"),
            metadata=norm.get("metadata"),
            state="incoming"
        )
        db.add(m)
        db.commit()
        db.refresh(m)

        # enqueue for worker processing
        try:
            enqueue_message_processing(m.id)
        except Exception as e:
            logger.exception("Failed to enqueue message %s: %s", m.id, e)

        return m.id
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
