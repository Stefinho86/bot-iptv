# db.py — get_assignment

```
async def get_assignment(aid):
    async with _pool.acquire() as c:
        return await c.fetchrow("SELECT * FROM assignments WHERE id=$1", aid)


```
