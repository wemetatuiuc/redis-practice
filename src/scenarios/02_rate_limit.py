"""场景练习：固定窗口限流 — INCR + EXPIRE，每分钟最多 N 次请求"""

import time

from src.client import get_redis


def is_allowed(r, user_id: str, limit: int = 10, window_seconds: int = 60) -> bool:
    """
    固定窗口限流：按时间窗口计数。
    窗口 key 示例：ratelimit:user42:29312345（29312345 = 当前分钟编号）
    """
    window_id = int(time.time()) // window_seconds
    key = f"ratelimit:{user_id}:{window_id}"

    count = r.incr(key)
    if count == 1:
        r.expire(key, window_seconds)

    return count <= limit


def main():
    r = get_redis()
    user_id = "demo-user"
    limit = 5  # 演示用：每分钟 5 次

    # 清理可能残留的窗口 key
    for pattern_suffix in range(int(time.time()) // 60 - 1, int(time.time()) // 60 + 2):
        r.delete(f"ratelimit:{user_id}:{pattern_suffix}")

    print(f"=== 模拟对 user={user_id} 连续发 8 次请求（限制 {limit}/分钟）===")
    for i in range(1, 9):
        allowed = is_allowed(r, user_id, limit=limit)
        status = "ALLOW" if allowed else "DENY (429)"
        print(f"  请求 #{i}: {status}")

    print("\n=== 查看当前窗口计数 ===")
    window_id = int(time.time()) // 60
    key = f"ratelimit:{user_id}:{window_id}"
    print(f"  key={key}, count={r.get(key)}, ttl={r.ttl(key)}s")

    r.delete(key)
    print("\nDone.")


if __name__ == "__main__":
    main()
