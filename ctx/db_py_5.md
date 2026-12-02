# db.py — parte 5/12

```
    async with _pool.acquire() as c:
        if await c.fetchval("SELECT 1 FROM admins WHERE user_id=$1", uid) is not None:
            return True
        if username:
            return await c.fetchval(
                "SELECT 1 FROM admin_names WHERE lower(username)=lower($1)", username) is not None
    return False


async def add_admin_name(username, by):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO admin_names(username,added_by,added_at) VALUES($1,$2,$3) "
                        "ON CONFLICT(username) DO NOTHING", username.lstrip("@"), by, now())


async def del_admin_name(username):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM admin_names WHERE lower(username)=lower($1)",
                        username.lstrip("@"))


async def list_admin_names():
    async with _pool.acquire() as c:
        return await c.fetch("SELECT username FROM admin_names ORDER BY added_at")


async def add_admin(uid, username, by):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO admins(user_id,username,added_by,added_at) VALUES($1,$2,$3,$4) "
                        "ON CONFLICT(user_id) DO NOTHING", uid, username, by, now())


async def del_admin(uid):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM admins WHERE user_id=$1", uid)


async def list_admins():
    async with _pool.acquire() as c:
        return await c.fetch("SELECT user_id, username FROM admins ORDER BY added_at")


async def set_anon_verified(chat_id, user_id):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO anon_verified(chat_id,user_id,verified_at) VALUES($1,$2,$3) "
                        "ON CONFLICT(chat_id) DO UPDATE SET user_id=excluded.user_id, "
                        "verified_at=excluded.verified_at", chat_id, user_id, now())


async def get_anon_verified(chat_id):
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT user_id FROM anon_verified WHERE chat_id=$1", chat_id)


async def clear_anon_verified(chat_id):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM anon_verified WHERE chat_id=$1", chat_id)


async def clear_anon_by_user(uid):
```
