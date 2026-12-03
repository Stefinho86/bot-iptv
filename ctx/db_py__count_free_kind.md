# db.py — count_free_kind

```
async def count_free_kind(kind):
    async with _pool.acquire() as c:
        if kind:
            return await c.fetchval("SELECT COUNT(*) FROM lists WHERE status='free' AND kind=$1", kind)
        return await c.fetchval("SELECT COUNT(*) FROM lists WHERE status='free'")


```
