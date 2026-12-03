# db.py — ensure_user

```
async def ensure_user(uid):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO users(user_id,first_seen) VALUES($1,$2) "
                        "ON CONFLICT(user_id) DO NOTHING", uid, now())


```
