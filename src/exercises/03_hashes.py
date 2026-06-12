"""练习：Hash 类型 — HSET / HGET / HGETALL（存对象/用户信息）"""

from src.client import get_redis


def main():
    r = get_redis()
    key = "user:1001"

    r.delete(key)
    r.hset(key, mapping={"name": "Bob", "email": "bob@example.com", "age": "28"})

    print("HGET name ->", r.hget(key, "name"))
    print("HGETALL ->", r.hgetall(key))

    r.hincrby(key, "age", 1)
    print("After birthday, age ->", r.hget(key, "age"))

    r.delete(key)
    print("Done.")


if __name__ == "__main__":
    main()
