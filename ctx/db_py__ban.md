# db.py — ban

```
async def ban(uid, reason):
    async with _pool.acquire() as c:
        await c.execute("UPDATE users SET banned=TRUE, ban_reason=$1 WHERE user_id=$2", reason, uid)


```
