"""场景练习：排行榜分页 — ZREVRANGE 按分数降序取页"""

from src.client import get_redis


def seed_leaderboard(r, key: str) -> None:
    players = {
        f"player-{i:02d}": score
        for i, score in enumerate(
            [1500, 980, 1200, 2100, 870, 1650, 1100, 1900, 750, 2000,
             1300, 900, 1750, 1050, 1400],
            start=1,
        )
    }
    r.zadd(key, players)


def get_leaderboard_page(r, key: str, page: int, page_size: int = 5) -> list[tuple[str, float]]:
    start = (page - 1) * page_size
    end = start + page_size - 1
    return r.zrevrange(key, start, end, withscores=True)


def get_player_rank(r, key: str, player: str) -> int | None:
    rank = r.zrevrank(key, player)
    return rank + 1 if rank is not None else None


def main():
    r = get_redis()
    key = "leaderboard:season-1"
    r.delete(key)
    seed_leaderboard(r, key)

    print("=== 排行榜 Top 5（第 1 页）===")
    for rank, (player, score) in enumerate(get_leaderboard_page(r, key, page=1), start=1):
        print(f"  #{rank} {player}: {score:.0f}")

    print("\n=== 排行榜第 2 页 ===")
    for rank, (player, score) in enumerate(get_leaderboard_page(r, key, page=2), start=6):
        print(f"  #{rank} {player}: {score:.0f}")

    print("\n=== 查询单个玩家排名 ===")
    target = "player-04"
    rank = get_player_rank(r, key, target)
    score = r.zscore(key, target)
    print(f"  {target}: 排名第 {rank}, 分数 {score:.0f}")

    print("\n=== 总数与分页信息 ===")
    total = r.zcard(key)
    page_size = 5
    total_pages = (total + page_size - 1) // page_size
    print(f"  共 {total} 人, 每页 {page_size} 条, 共 {total_pages} 页")

    r.delete(key)
    print("\nDone.")


if __name__ == "__main__":
    main()
