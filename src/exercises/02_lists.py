"""练习：List 类型 — LPUSH / RPUSH / LPOP / LRANGE（消息队列基础）"""

from src.client import get_redis


def main():
    r = get_redis()
    key = "queue:tasks"

    r.delete(key)
    r.rpush(key, "task-1", "task-2", "task-3")
    r.lpush(key, "urgent-task")

    print("All tasks:", r.lrange(key, 0, -1))
    print("Pop from left:", r.lpop(key))
    print("Remaining:", r.lrange(key, 0, -1))

    r.delete(key)
    print("Done.")


if __name__ == "__main__":
    main()
