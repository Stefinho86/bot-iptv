# db.py — free_lists

```
async def free_lists(limit=15):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT id,kind,label,added_at,scadenza FROM lists WHERE status='free' "
            "ORDER BY id DESC LIMIT $1", limit)


```
