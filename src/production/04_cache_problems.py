"""生产模拟：缓存三大问题演示 — 穿透 / 击穿 / 雪崩（简化版）"""

import json
import threading
import time

from src.client import get_redis

# 只有 user:1 和 user:2 存在于「数据库」
FAKE_DB = {
    "1": {"id": "1", "name": "Alice"},
    "2": {"id": "2", "name": "Bob"},
}

# 标记空结果的缓存，防止穿透
NULL_MARKER = "__NULL__"


def fetch_from_db(user_id: str) -> dict | None:
    time.sleep(0.1)
    return FAKE_DB.get(user_id)


def get_user_with_null_cache(r, user_id: str, ttl: int = 30) -> dict | None:
    """防穿透：数据库也没有的结果，缓存空标记，避免反复打 DB"""
    key = f"cache:user:{user_id}"
    cached = r.get(key)
    if cached == NULL_MARKER:
        return None
    if cached is not None:
        return json.loads(cached)

    user = fetch_from_db(user_id)
    if user is None:
        r.set(key, NULL_MARKER, ex=ttl)
    else:
        r.set(key, json.dumps(user), ex=ttl)
    return user


def demo_cache_penetration(r) -> None:
    print("=== 1. 缓存穿透（查询不存在的数据）===")
    r.delete("cache:user:999")
    for i in range(3):
        print(f"  第 {i + 1} 次查 user:999 -> ", end="")
        t0 = time.perf_counter()
        result = get_user_with_null_cache(r, "999")
        print(f"{result}, 耗时 {time.perf_counter() - t0:.3f}s")
    print("  第 1 次走 DB；后续命中空缓存，不再打 DB")


def demo_cache_breakdown(r) -> None:
    print("\n=== 2. 缓存击穿（热点 key 过期瞬间）===")
    hot_key = "cache:hot:product"
    r.set(hot_key, json.dumps({"name": "iPhone"}), ex=2)
    print("  热点 key 已设置，TTL=2s，等待过期 ...")
    time.sleep(2.5)

    db_hits = {"count": 0}

    def query():
        val = r.get(hot_key)
        if val is None:
            db_hits["count"] += 1
            time.sleep(0.1)  # 模拟回源
            r.set(hot_key, json.dumps({"name": "iPhone"}), ex=30)

    threads = [threading.Thread(target=query) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print(f"  5 个并发请求同时发现过期，{db_hits['count']} 次回源 DB")
    print("  生产解法：互斥锁（见 03_distributed_lock）或逻辑过期")


def demo_cache_avalanche(r) -> None:
    print("\n=== 3. 缓存雪崩（大量 key 同时过期）===")
    keys = [f"cache:item:{i}" for i in range(10)]
    for k in keys:
        r.delete(k)

    # 不加随机 TTL：所有 key 同一秒过期
    base_ttl = 3
    for k in keys:
        r.set(k, "data", ex=base_ttl)
    print(f"  10 个 key 统一 TTL={base_ttl}s，等待同时过期 ...")
    time.sleep(base_ttl + 0.5)

    expired = sum(1 for k in keys if r.get(k) is None)
    print(f"  同时过期: {expired}/10 个 key 失效")
    print("  生产解法：TTL 加随机抖动，如 ex=300 + random(0,60)")


def main():
    r = get_redis()
    demo_cache_penetration(r)
    demo_cache_breakdown(r)
    demo_cache_avalanche(r)

    for k in r.keys("cache:*"):
        r.delete(k)
    print("\nDone.")


if __name__ == "__main__":
    main()
