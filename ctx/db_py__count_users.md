# db.py — count_users

```
async def count_users(escludi):
    async with _pool.acquire() as c:
        return await c.fetchval(
            "SELECT COUNT(*) FROM users WHERE user_id <> ALL($1::bigint[]) "
            "AND user_id NOT IN (SELECT user_id FROM admins) "
            "AND (username IS NULL OR lower(username) NOT IN "
            "     (SELECT lower(username) FROM admin_names))", list(escludi))


```
