"""练习：TTL / EXPIRE — 缓存过期"""

import time

from src.client import get_redis


def main():
    r = get_redis()
    key = "cache:session:abc123"

    r.set(key, "user_session_data", ex=5)
    print("TTL (seconds):", r.ttl(key))
    print("Value:", r.get(key))

    print("Waiting 6 seconds for expiry...")
    time.sleep(6)
    print("After expiry, value:", r.get(key))

    print("Done.")


if __name__ == "__main__":
    main()
