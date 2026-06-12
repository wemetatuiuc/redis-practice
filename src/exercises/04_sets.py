"""练习：Set 类型 — SADD / SISMEMBER / SINTER（标签、去重）"""

from src.client import get_redis


def main():
    r = get_redis()

    r.delete("tags:python", "tags:redis", "tags:fastapi")
    r.sadd("tags:python", "backend", "scripting", "data")
    r.sadd("tags:redis", "cache", "backend", "database")
    r.sadd("tags:fastapi", "backend", "web")

    print("python tags:", r.smembers("tags:python"))
    print("'backend' in python?", r.sismember("tags:python", "backend"))
    print("Common tags (intersection):", r.sinter("tags:python", "tags:redis", "tags:fastapi"))

    r.delete("tags:python", "tags:redis", "tags:fastapi")
    print("Done.")


if __name__ == "__main__":
    main()
