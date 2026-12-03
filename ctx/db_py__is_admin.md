# db.py — is_admin

```
async def is_admin(uid, username=None):
    if uid in config.SUPER_ADMINS:
        return True
    async with _pool.acquire() as c:
        if await c.fetchval("SELECT 1 FROM admins WHERE user_id=$1", uid) is not None:
            return True
        if username:
            return await c.fetchval(
                "SELECT 1 FROM admin_names WHERE lower(username)=lower($1)", username) is not None
    return False


```
