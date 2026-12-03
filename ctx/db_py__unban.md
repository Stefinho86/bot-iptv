# db.py — unban

```
async def unban(uid):
    async with _pool.acquire() as c:
        await c.execute("UPDATE users SET banned=FALSE, ban_reason=NULL WHERE user_id=$1", uid)


```
