# db.py — all_logs

```
async def all_logs(limit=3000):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT g.id, g.ts, g.actor, g.action, g.detail, u.username, u.full_name "
            "FROM logs g LEFT JOIN users u ON u.user_id = g.actor "
            "ORDER BY g.id DESC LIMIT $1", limit)


```
