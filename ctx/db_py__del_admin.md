# db.py — del_admin

```
async def del_admin(uid):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM admins WHERE user_id=$1", uid)


```
