"""生产模拟：主从复制 — 写 Master，读 Replica，观察数据同步"""

import os
import time

import redis
from dotenv import load_dotenv

load_dotenv()


def get_master() -> redis.Redis:
    return redis.Redis(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        decode_responses=True,
    )


def get_replica() -> redis.Redis:
    return redis.Redis(
        host=os.getenv("REDIS_REPLICA_HOST", "localhost"),
        port=int(os.getenv("REDIS_REPLICA_PORT", "6380")),
        decode_responses=True,
    )


def main():
    master = get_master()
    replica = get_replica()

    try:
        master.ping()
        replica.ping()
    except redis.ConnectionError as e:
        print("连接失败。请先启动主从 Redis：")
        print("  docker compose -f docker-compose.replication.yml up -d")
        print(f"  错误: {e}")
        return

    key = "repl:demo"
    master.delete(key)

    print("=== 写入 Master ===")
    master.set(key, "hello-from-master")
    print(f"  Master GET -> {master.get(key)}")

    print("\n=== 等待复制到 Replica（通常 < 100ms）===")
    for i in range(10):
        value = replica.get(key)
        if value is not None:
            print(f"  Replica GET -> {value}  (第 {i + 1} 次尝试)")
            break
        time.sleep(0.05)
    else:
        print("  Replica 未同步，请检查 docker-compose.replication.yml 是否正常")

    print("\n=== 复制信息 ===")
    info = replica.info("replication")
    print(f"  role: {info.get('role')}")
    print(f"  master_host: {info.get('master_host')}")
    print(f"  master_port: {info.get('master_port')}")
    print(f"  master_link_status: {info.get('master_link_status')}")

    master.delete(key)
    print("\nDone.")


if __name__ == "__main__":
    main()
