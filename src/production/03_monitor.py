"""生产模拟：运维监控 — INFO / 内存 / 慢查询 / key 数量"""

from src.client import get_redis


def format_bytes(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f}{unit}" if unit != "B" else f"{n}{unit}"
        n /= 1024
    return f"{n:.1f}TB"


def main():
    r = get_redis()

    print("=== 基本信息 ===")
    info = r.info()
    print(f"  redis_version:  {info.get('redis_version')}")
    print(f"  uptime_days:    {info.get('uptime_in_days')} 天")
    print(f"  connected_clients: {info.get('connected_clients')}")
    print(f"  total_commands_processed: {info.get('total_commands_processed'):,}")

    print("\n=== 内存 ===")
    mem = r.info("memory")
    print(f"  used_memory_human:   {mem.get('used_memory_human')}")
    print(f"  used_memory_peak_human: {mem.get('used_memory_peak_human')}")
    maxmem = mem.get("maxmemory")
    print(f"  maxmemory:           {format_bytes(maxmem) if maxmem else '无限制'}")

    print("\n=== Key 统计 ===")
    print(f"  db0 keys: {r.dbsize()}")

    print("\n=== 慢查询（最近 5 条）===")
    slowlog = r.slowlog_get(5)
    if not slowlog:
        print("  （暂无慢查询）")
    else:
        for entry in slowlog:
            duration_ms = entry["duration"] / 1000
            cmd = " ".join(str(c) for c in entry["command"][:6])
            print(f"  #{entry['id']} {duration_ms:.2f}ms  {cmd}")

    print("\n=== 持久化 ===")
    persistence = r.info("persistence")
    print(f"  rdb_last_save_time: {persistence.get('rdb_last_save_time')}")
    print(f"  aof_enabled:        {persistence.get('aof_enabled')}")

    print("\n说明：生产环境应定期看 used_memory、connected_clients、slowlog。")
    print("      可用 redis-cli INFO / SLOWLOG GET / DBSIZE 做同样的事。")
    print("\nDone.")


if __name__ == "__main__":
    main()
