# db.py — del_admin_name

```
async def del_admin_name(username):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM admin_names WHERE lower(username)=lower($1)",
                        username.lstrip("@"))


```
