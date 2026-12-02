# db.py — parte 5/5

```
            "ORDER BY first_seen DESC", list(escludi))


async def banned_users_list():
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT user_id, username, full_name, ban_reason FROM users "
            "WHERE banned = TRUE ORDER BY first_seen DESC")


async def all_users(offset, limit, escludi):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT user_id, username, full_name, banned FROM users "
            "WHERE user_id <> ALL($3::bigint[]) "
            "AND user_id NOT IN (SELECT user_id FROM admins) "
            "AND (username IS NULL OR lower(username) NOT IN "
            "     (SELECT lower(username) FROM admin_names)) "
            "ORDER BY first_seen DESC OFFSET $1 LIMIT $2",
            offset, limit, list(escludi))


async def count_users(escludi):
    async with _pool.acquire() as c:
        return await c.fetchval(
            "SELECT COUNT(*) FROM users WHERE user_id <> ALL($1::bigint[]) "
            "AND user_id NOT IN (SELECT user_id FROM admins) "
            "AND (username IS NULL OR lower(username) NOT IN "
            "     (SELECT lower(username) FROM admin_names))", list(escludi))


async def banned_users(offset, limit):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT user_id, username, full_name, ban_reason FROM users "
            "WHERE banned = TRUE ORDER BY first_seen DESC OFFSET $1 LIMIT $2", offset, limit)


async def count_banned():
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT COUNT(*) FROM users WHERE banned = TRUE")


async def all_admins():
    async with _pool.acquire() as c:
        return await c.fetch("SELECT user_id, username FROM admins ORDER BY added_at")


async def get_list(lid):
    async with _pool.acquire() as c:
        return await c.fetchrow("SELECT * FROM lists WHERE id=$1", lid)


async def free_lists_kind(kind, offset, limit):
    async with _pool.acquire() as c:
        if kind:
            return await c.fetch(
                "SELECT id,kind,label,payload,added_at,scadenza FROM lists "
                "WHERE status='free' AND kind=$1 ORDER BY id ASC OFFSET $2 LIMIT $3",
                kind, offset, limit)
        return await c.fetch(
            "SELECT id,kind,label,payload,added_at,scadenza FROM lists "
            "WHERE status='free' ORDER BY id ASC OFFSET $1 LIMIT $2", offset, limit)


async def count_free_kind(kind):
    async with _pool.acquire() as c:
        if kind:
            return await c.fetchval("SELECT COUNT(*) FROM lists WHERE status='free' AND kind=$1", kind)
        return await c.fetchval("SELECT COUNT(*) FROM lists WHERE status='free'")


async def set_payload(lid, payload):
    async with _pool.acquire() as c:
        await c.execute("UPDATE lists SET payload=$1 WHERE id=$2",
                        json.dumps(payload, ensure_ascii=False), lid)


async def del_list(lid):
    async with _pool.acquire() as c:
        return await c.fetchval("DELETE FROM lists WHERE id=$1 AND status='free' RETURNING id",
                                int(lid))
```
