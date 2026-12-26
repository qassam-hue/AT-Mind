"""Worker entrypoint (RQ)."""
import os

from redis import Redis
from rq import Worker, Queue

from app.core.config import settings

redis = Redis.from_url(settings.redis_url)
queue = Queue(settings.queue_name, connection=redis)

if __name__ == "__main__":
    w = Worker([queue], connection=redis)
    w.work()
