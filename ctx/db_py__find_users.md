# db.py — find_users

```
async def find_users(q):
    q2 = q.lstrip("@")
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT * FROM users WHERE user_id::text=$1 OR username ILIKE $2 LIMIT 10",
            q2, f"%{q2}%")


```
