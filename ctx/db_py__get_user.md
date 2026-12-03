# db.py — get_user

```
async def get_user(uid):
    async with _pool.acquire() as c:
        return await c.fetchrow("SELECT * FROM users WHERE user_id=$1", uid)


```
