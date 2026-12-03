# db.py — count_banned

```
async def count_banned():
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT COUNT(*) FROM users WHERE banned = TRUE")


```
