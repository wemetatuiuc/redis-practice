"""Redis 辅助工具类 — 常用操作封装"""

from typing import Any, Optional

import redis

from src.client import get_redis


class RedisHelper:
    """Redis 操作的便利封装"""

    def __init__(self, client: redis.Redis | None = None):
        self.client = client or get_redis()

    def get(self, key: str) -> Optional[str]:
        return self.client.get(key)

    def set(self, key: str, value: Any, ex: Optional[int] = None) -> bool:
        return self.client.set(key, value, ex=ex)

    def delete(self, *keys: str) -> int:
        return self.client.delete(*keys)

    def exists(self, key: str) -> bool:
        return self.client.exists(key) > 0

    def ttl(self, key: str) -> int:
        return self.client.ttl(key)

    def expire(self, key: str, seconds: int) -> bool:
        return self.client.expire(key, seconds)

    def flush_all(self):
        """清空所有数据库（仅用于测试！）"""
        self.client.flushall()

    def health_check(self) -> bool:
        try:
            self.client.ping()
            return True
        except redis.ConnectionError:
            return False
