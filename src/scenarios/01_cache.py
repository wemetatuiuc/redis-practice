"""场景练习：Cache-Aside 缓存模式 — 先查 Redis，未命中再查「假数据库」"""

import json
import time

from src.client import get_redis

# 模拟慢数据库
FAKE_DB = {
    "1001": {"id": "1001", "name": "Alice", "email": "alice@example.com"},
    "1002": {"id": "1002", "name": "Bob", "email": "bob@example.com"},
}


def fetch_from_db(user_id: str) -> dict | None:
    print(f"  [DB] 查询 user_id={user_id} ...")
    time.sleep(0.2)  # 模拟数据库延迟
    return FAKE_DB.get(user_id)


def get_user(r, user_id: str, ttl: int = 60) -> dict | None:
    cache_key = f"cache:user:{user_id}"
    cached = r.get(cache_key)

    if cached is not None:
        print(f"  [CACHE HIT] {cache_key}")
        return json.loads(cached)

    print(f"  [CACHE MISS] {cache_key}")
    user = fetch_from_db(user_id)
    if user is not None:
        r.set(cache_key, json.dumps(user), ex=ttl)
        print(f"  [CACHE SET] TTL={ttl}s")
    return user


def invalidate_user_cache(r, user_id: str) -> None:
    r.delete(f"cache:user:{user_id}")
    print(f"  [CACHE INVALIDATE] cache:user:{user_id}")


def main():
    r = get_redis()
    r.delete("cache:user:1001", "cache:user:1002")

    print("=== 第一次请求（冷启动，走数据库）===")
    t0 = time.perf_counter()
    user = get_user(r, "1001")
    print(f"  结果: {user['name']}, 耗时 {time.perf_counter() - t0:.3f}s")

    print("\n=== 第二次请求（缓存命中，不走数据库）===")
    t0 = time.perf_counter()
    user = get_user(r, "1001")
    print(f"  结果: {user['name']}, 耗时 {time.perf_counter() - t0:.3f}s")

    print("\n=== 模拟数据更新，主动失效缓存 ===")
    invalidate_user_cache(r, "1001")
    print("=== 失效后再次请求（重新走数据库）===")
    get_user(r, "1001")

    r.delete("cache:user:1001", "cache:user:1002")
    print("\nDone.")


if __name__ == "__main__":
    main()
