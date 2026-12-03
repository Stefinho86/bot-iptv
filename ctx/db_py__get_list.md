# db.py — get_list

```
async def get_list(lid):
    async with _pool.acquire() as c:
        return await c.fetchrow("SELECT * FROM lists WHERE id=$1", lid)


```
