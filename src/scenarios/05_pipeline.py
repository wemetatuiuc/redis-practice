"""场景练习：Pipeline 批量操作 — 对比逐条 vs 管道化的性能"""

import time

from src.client import get_redis


def bench_individual(r, n: int) -> float:
    prefix = "bench:individual"
    r.delete(*[f"{prefix}:{i}" for i in range(n)])

    start = time.perf_counter()
    for i in range(n):
        r.set(f"{prefix}:{i}", f"value-{i}")
    elapsed = time.perf_counter() - start

    r.delete(*[f"{prefix}:{i}" for i in range(n)])
    return elapsed


def bench_pipeline(r, n: int) -> float:
    prefix = "bench:pipeline"
    r.delete(*[f"{prefix}:{i}" for i in range(n)])

    start = time.perf_counter()
    pipe = r.pipeline()
    for i in range(n):
        pipe.set(f"{prefix}:{i}", f"value-{i}")
    pipe.execute()
    elapsed = time.perf_counter() - start

    r.delete(*[f"{prefix}:{i}" for i in range(n)])
    return elapsed


def main():
    r = get_redis()
    n = 1000

    print(f"=== 写入 {n} 个 key：逐条 vs Pipeline ===")
    t_individual = bench_individual(r, n)
    t_pipeline = bench_pipeline(r, n)

    print(f"  逐条 SET:   {t_individual:.3f}s")
    print(f"  Pipeline:   {t_pipeline:.3f}s")
    if t_pipeline > 0:
        print(f"  Pipeline 约快 {t_individual / t_pipeline:.1f}x")

    print("\n说明：Pipeline 把多条命令打包一次发送，减少网络往返（RTT）。")
    print("生产环境中批量读写、缓存预热等场景常用此优化。")
    print("\nDone.")


if __name__ == "__main__":
    main()
