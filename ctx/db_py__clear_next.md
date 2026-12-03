# db.py — clear_next

```
async def clear_next(uid):
    async with _pool.acquire() as c:
        await c.execute("UPDATE users SET next_available=NULL WHERE user_id=$1", uid)


```
