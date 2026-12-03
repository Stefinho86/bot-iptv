# db.py — set_next

```
async def set_next(uid, when):
    async with _pool.acquire() as c:
        await c.execute("UPDATE users SET last_request=$1, next_available=$2 WHERE user_id=$3",
                        now(), when, uid)


```
