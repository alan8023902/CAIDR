import json
from typing import Any

import redis

from app.core.config import settings


class CacheService:
    def __init__(self):
        self._client = None
        if settings.redis_url:
            try:
                self._client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
                self._client.ping()
            except Exception:
                self._client = None

    def enabled(self) -> bool:
        return self._client is not None

    def get_json(self, key: str) -> Any | None:
        if not self._client:
            return None
        value = self._client.get(key)
        if not value:
            return None
        return json.loads(value)

    def set_json(self, key: str, value: Any, ttl_seconds: int | None = None) -> None:
        if not self._client:
            return
        ttl = ttl_seconds or settings.cache_ttl_seconds
        self._client.setex(key, ttl, json.dumps(value, ensure_ascii=False))

    def delete(self, key: str) -> None:
        if not self._client:
            return
        self._client.delete(key)
