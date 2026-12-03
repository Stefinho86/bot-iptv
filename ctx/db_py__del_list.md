# db.py — del_list

```
async def del_list(lid):
    async with _pool.acquire() as c:
        return await c.fetchval("DELETE FROM lists WHERE id=$1 AND status='free' RETURNING id",
                                int(lid))
```
