# db.py — clear_anon_by_user

```
async def clear_anon_by_user(uid):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM anon_verified WHERE user_id=$1", uid)


```
