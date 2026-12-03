# db.py — find_by_username

```
async def find_by_username(name):
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT user_id FROM users WHERE username ILIKE $1 LIMIT 1", name)


```
