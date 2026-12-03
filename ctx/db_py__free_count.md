# db.py — free_count

```
async def free_count():
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT COUNT(*) FROM lists WHERE status='free'")


```
