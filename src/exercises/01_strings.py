"""练习：String 类型 — SET / GET / INCR / MSET"""

from src.client import get_redis


def main():
    r = get_redis()
    r.ping()
    print("Connected to Redis")

    r.set("user:name", "Alice")
    r.set("user:visits", 0)

    print("GET user:name ->", r.get("user:name"))
    print("INCR user:visits ->", r.incr("user:visits"))
    print("INCR user:visits ->", r.incr("user:visits"))

    r.mset({"product:1": "iPhone", "product:2": "MacBook"})
    print("MGET products ->", r.mget(["product:1", "product:2"]))

    r.delete("user:name", "user:visits", "product:1", "product:2")
    print("Done. Keys cleaned up.")


if __name__ == "__main__":
    main()
