from datetime import datetime
from typing import Dict, Any, List

def _now_iso():
    return datetime.utcnow().isoformat() + "Z"

def normalize_facebook(messaging: Dict[str, Any]) -> Dict[str, Any]:
    sender = messaging.get("sender", {}).get("id")
    recipient = messaging.get("recipient", {}).get("id")
    msg = messaging.get("message", {}) or {}
    mid = msg.get("mid") or f"fb_{sender}_{int(datetime.utcnow().timestamp())}"
    text = msg.get("text")
    attachments: List[Dict[str, Any]] = []
    for a in msg.get("attachments", []) or []:
        attachments.append({
            "type": a.get("type"),
            "url": a.get("payload", {}).get("url"),
            "name": None,
            "extra": a.get("payload")
        })
    return {
        "channel": "facebook",
        "channel_message_id": mid,
        "sender_id": str(sender),
        "text": text,
        "attachments": attachments,
        "received_at": _now_iso(),
        "metadata": {"raw": messaging, "page_id": recipient}
    }

def normalize_whatsapp(payload: Dict[str, Any]) -> Dict[str, Any]:
    # expects top-level WhatsApp webhook body; use first message entry
    messages = payload.get("messages") or []
    if not messages:
        return {}
    msg = messages[0]
    mid = msg.get("id")
    sender = msg.get("from")
    text = msg.get("text", {}).get("body")
    attachments = []
    if msg.get("image"):
        attachments.append({"type": "image", "url": msg["image"].get("link"), "name": None, "extra": msg["image"]})
    ts = msg.get("timestamp")
    try:
        received_at = datetime.utcfromtimestamp(int(ts)).isoformat() + "Z" if ts else _now_iso()
    except Exception:
        received_at = _now_iso()
    return {
        "channel": "whatsapp",
        "channel_message_id": mid,
        "sender_id": str(sender),
        "text": text,
        "attachments": attachments,
        "received_at": received_at,
        "metadata": {"raw": payload}
    }

def normalize_tiktok(payload: Dict[str, Any]) -> Dict[str, Any]:
    sender = payload.get("from_user_id") or payload.get("user_id")
    mid = payload.get("message_id") or f"tiktok_{sender}_{int(datetime.utcnow().timestamp())}"
    text = payload.get("text") or payload.get("comment") or ""
    return {
        "channel": "tiktok",
        "channel_message_id": mid,
        "sender_id": str(sender),
        "text": text,
        "attachments": [],
        "received_at": _now_iso(),
        "metadata": {"raw": payload}
    }
