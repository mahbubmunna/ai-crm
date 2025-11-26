from redis import Redis
from rq import Queue
from app.core.config import settings

redis_conn = Redis.from_url(settings.REDIS_URL)
q = Queue("messages", connection=redis_conn, default_timeout=300)

def enqueue_message_processing(message_id: int):
    # enqueue the worker function path as a string
    q.enqueue("app.workers.message_worker.process_message", message_id)
