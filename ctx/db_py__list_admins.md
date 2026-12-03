# db.py — list_admins

```
async def list_admins():
    async with _pool.acquire() as c:
        return await c.fetch("SELECT user_id, username FROM admins ORDER BY added_at")


```
