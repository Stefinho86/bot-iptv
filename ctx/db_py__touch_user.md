# db.py — touch_user

```
async def touch_user(uid, username, full_name):
    async with _pool.acquire() as c:
        await c.execute(
            "INSERT INTO users(user_id,username,full_name,first_seen) VALUES($1,$2,$3,$4) "
            "ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, "
            "full_name=excluded.full_name", uid, username, full_name, now())
        if username:
            migrato = await c.fetchval(
                "DELETE FROM admin_names WHERE lower(username)=lower($1) RETURNING username",
                username)
            if migrato:
                await c.execute(
                    "INSERT INTO admins(user_id,username,added_at) VALUES($1,$2,$3) "
                    "ON CONFLICT(user_id) DO NOTHING", uid, username, now())


```
