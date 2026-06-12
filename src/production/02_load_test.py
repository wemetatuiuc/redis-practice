"""生产模拟：并发压测 — 多线程 INCR，观察 Redis 吞吐"""

import threading
import time

from src.client import get_redis


def worker(r, key: str, iterations: int, results: list) -> None:
    for _ in range(iterations):
        r.incr(key)
    results.append(iterations)


def main():
    r = get_redis()
    key = "loadtest:counter"
    r.delete(key)

    num_threads = 10
    iterations_per_thread = 500
    total_ops = num_threads * iterations_per_thread

    print(f"=== 并发压测：{num_threads} 线程 × {iterations_per_thread} INCR = {total_ops} 次 ===")
    threads = []
    results = []

    start = time.perf_counter()
    for _ in range(num_threads):
        t = threading.Thread(target=worker, args=(r, key, iterations_per_thread, results))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()
    elapsed = time.perf_counter() - start

    final_count = int(r.get(key))
    qps = total_ops / elapsed

    print(f"  耗时:     {elapsed:.3f}s")
    print(f"  QPS:      {qps:,.0f} ops/s")
    print(f"  最终计数: {final_count} (预期 {total_ops})")
    print(f"  一致性:   {'OK' if final_count == total_ops else 'MISMATCH'}")

    r.delete(key)
    print("\n说明：INCR 是原子操作，高并发下计数仍准确。本地结果受机器/网络影响。")
    print("\nDone.")


if __name__ == "__main__":
    main()
