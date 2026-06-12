"""场景练习：分布式锁 — SET NX EX + Lua 脚本安全释放"""

import time
import uuid

from src.client import get_redis

# 只有锁的持有者才能释放，避免误删别人的锁
RELEASE_LOCK_SCRIPT = """
if redis.call("get", KEYS[1]) == ARGV[1] then
    return redis.call("del", KEYS[1])
else
    return 0
end
"""


def acquire_lock(r, resource: str, ttl_seconds: int = 10) -> str | None:
    token = str(uuid.uuid4())
    acquired = r.set(f"lock:{resource}", token, nx=True, ex=ttl_seconds)
    return token if acquired else None


def release_lock(r, resource: str, token: str) -> bool:
    result = r.eval(RELEASE_LOCK_SCRIPT, 1, f"lock:{resource}", token)
    return bool(result)


def do_work(resource: str, holder: str) -> None:
    print(f"  [{holder}] 正在处理 {resource} ...")
    time.sleep(0.3)
    print(f"  [{holder}] 处理完成")


def main():
    r = get_redis()
    resource = "order:pay:9001"
    r.delete(f"lock:{resource}")

    print("=== Worker A 获取锁并执行业务 ===")
    token_a = acquire_lock(r, resource, ttl_seconds=10)
    if token_a:
        print(f"  Worker A 获得锁, token={token_a[:8]}...")

        print("\n=== Worker B 尝试获取已被占用的锁（A 仍持有）===")
        token_b = acquire_lock(r, resource, ttl_seconds=10)
        if token_b:
            print("  Worker B 获得锁（不应出现）")
            release_lock(r, resource, token_b)
        else:
            print("  Worker B 获取锁失败（预期行为：锁已被占用）")

        do_work(resource, "Worker A")
        released = release_lock(r, resource, token_a)
        print(f"  Worker A 释放锁: {'成功' if released else '失败'}")
    else:
        print("  Worker A 获取锁失败")

    print("\n=== A 释放后，Worker B 再次尝试 ===")
    token_b = acquire_lock(r, resource, ttl_seconds=10)
    if token_b:
        print(f"  Worker B 获得锁, token={token_b[:8]}...")
        release_lock(r, resource, token_b)
        print("  Worker B 释放锁")

    print("\n=== 演示：用错误 token 释放锁会被拒绝 ===")
    token_c = acquire_lock(r, resource, ttl_seconds=10)
    fake_token = "wrong-token"
    released = release_lock(r, resource, fake_token)
    print(f"  错误 token 释放: {'成功' if released else '失败（预期）'}")
    release_lock(r, resource, token_c)

    r.delete(f"lock:{resource}")
    print("\nDone.")


if __name__ == "__main__":
    main()
