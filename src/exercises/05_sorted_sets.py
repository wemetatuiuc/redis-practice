"""练习：Sorted Set 类型 — ZADD / ZRANGE / ZREVRANGE（排行榜）"""

from src.client import get_redis


def main():
    r = get_redis()
    key = "leaderboard"

    r.delete(key)
    r.zadd(key, {"Alice": 1200, "Bob": 980, "Charlie": 1500, "Diana": 1100})

    print("Top 3 (desc):", r.zrevrange(key, 0, 2, withscores=True))
    print("Alice rank (0-based, desc):", r.zrevrank(key, "Alice"))
    print("Alice score:", r.zscore(key, "Alice"))

    r.zincrby(key, 400, "Bob")
    print("After Bob +400:", r.zrevrange(key, 0, -1, withscores=True))

    r.delete(key)
    print("Done.")


if __name__ == "__main__":
    main()
