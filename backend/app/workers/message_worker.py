from app.core.db import SessionLocal
from app.core.models import Message, Outbox
from app.services.ai_service import simple_agent_reply
import json

def process_message(message_id: int):
    db = SessionLocal()
    try:
        m = db.query(Message).get(message_id)
        if not m:
            return
        # run simple AI reply
        reply = simple_agent_reply(m.text or "")
        # Create Outbox event to send a reply later (or immediate)
        out = Outbox(aggregate_type="message_reply", aggregate_id=m.id, payload={"reply": reply, "channel": m.channel, "to": m.sender_id})
        db.add(out)
        m.state = "ai_draft"
        db.commit()
    finally:
        db.close()
