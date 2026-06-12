# Redis Practice

本地 Redis 练习项目，用 Python 跑一组小脚本，覆盖常用数据类型到生产场景。

## 快速开始

```bash
# 1. 启动 Redis（Docker）
docker compose up -d

# 2. 创建虚拟环境并安装依赖
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. 复制环境变量（默认即可）
cp .env.example .env

# 4. 跑练习脚本（在项目根目录执行）
python -m src.exercises.01_strings
python -m src.exercises.02_lists
python -m src.exercises.03_hashes
python -m src.exercises.04_sets
python -m src.exercises.05_sorted_sets
python -m src.exercises.06_expiry
```

## 第一阶段：基础练习（01–06）

| 脚本 | 内容 |
|------|------|
| `01_strings` | SET / GET / INCR / MSET |
| `02_lists` | 队列：LPUSH / RPUSH / LPOP |
| `03_hashes` | 存对象：HSET / HGETALL |
| `04_sets` | 标签去重：SADD / SINTER |
| `05_sorted_sets` | 排行榜：ZADD / ZREVRANGE |
| `06_expiry` | 缓存过期：EX / TTL |

## 第二阶段：场景练习（scenarios/）

接近真实开发的常见模式：

```bash
python -m src.scenarios.01_cache              # Cache-Aside 缓存
python -m src.scenarios.02_rate_limit         # 固定窗口限流
python -m src.scenarios.03_distributed_lock   # 分布式锁 NX+EX
python -m src.scenarios.04_leaderboard        # 排行榜分页
python -m src.scenarios.05_pipeline           # Pipeline 性能对比
```

| 脚本 | 内容 | 生产对应 |
|------|------|----------|
| `01_cache` | 先查 Redis，未命中回源 DB | 缓存层设计 |
| `02_rate_limit` | INCR + EXPIRE 限流 | API 防刷 |
| `03_distributed_lock` | SET NX EX + Lua 释放 | 并发互斥 |
| `04_leaderboard` | ZREVRANGE 分页 | 游戏/活动排行榜 |
| `05_pipeline` | 批量命令打包 | 高 QPS 优化 |

## 第三阶段：生产模拟（production/）

```bash
# 主从复制需单独启动（Master 6379 + Replica 6380）
docker compose -f docker-compose.replication.yml up -d

python -m src.production.01_replication      # 主从同步演示
python -m src.production.02_load_test        # 多线程并发压测
python -m src.production.03_monitor          # INFO / 内存 / 慢查询
python -m src.production.04_cache_problems   # 穿透 / 击穿 / 雪崩
```

| 脚本 | 内容 |
|------|------|
| `01_replication` | 写 Master、读 Replica，观察复制 |
| `02_load_test` | 10 线程 × 500 INCR，验证原子性 |
| `03_monitor` | 运维常用监控指标 |
| `04_cache_problems` | 缓存三大经典问题（简化演示） |

## 不用 Docker？

如果你本机已经装了 Redis，确保它在 `localhost:6379` 运行即可，跳过 `docker compose` 那步。

主从练习需要两个实例，推荐用 `docker-compose.replication.yml`。
