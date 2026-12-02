# db.py — parte 4/5

```
            "  ORDER BY id DESC LIMIT 1) RETURNING id", uid, now())


async def set_thanked(aid, si):
    """Forzatura manuale: si=True registra il ringraziamento, si=False lo toglie."""
    async with _pool.acquire() as c:
        if si:
            await c.execute("UPDATE assignments SET thanked_at=$2, "
                            "thanks_deadline=COALESCE(thanks_deadline,$2) WHERE id=$1",
                            aid, now())
        else:
            await c.execute("UPDATE assignments SET thanked_at=NULL, "
                            "thanks_deadline=$2 WHERE id=$1",
                            aid, now() - dt.timedelta(minutes=1))


async def utenti_con_assegnazioni():
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT u.user_id, u.username, u.full_name, COUNT(a.id) AS tot "
            "FROM assignments a JOIN users u ON u.user_id=a.user_id "
            "GROUP BY u.user_id, u.username, u.full_name "
            "ORDER BY COALESCE(u.full_name, u.username)")


async def assegnazioni_utente(uid, limit=25):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT a.*, l.kind, l.label FROM assignments a "
            "LEFT JOIN lists l ON l.id=a.list_id WHERE a.user_id=$1 "
            "ORDER BY a.id DESC LIMIT $2", uid, limit)


async def last_assignment(uid):
    async with _pool.acquire() as c:
        return await c.fetchrow(
            "SELECT a.*, l.kind, l.label FROM assignments a JOIN lists l ON l.id=a.list_id "
            "WHERE a.user_id=$1 AND a.revoked=FALSE ORDER BY a.id DESC LIMIT 1", uid)


async def assignments(limit=20):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT a.*, l.kind, l.label, u.username, u.full_name FROM assignments a "
            "JOIN lists l ON l.id=a.list_id LEFT JOIN users u ON u.user_id=a.user_id "
            "ORDER BY a.id DESC LIMIT $1", limit)


async def count_assignments():
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT COUNT(*) FROM assignments")


async def assignments_page(offset, limit):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT a.*, l.kind, l.label, u.username, u.full_name FROM assignments a "
            "JOIN lists l ON l.id=a.list_id LEFT JOIN users u ON u.user_id=a.user_id "
            "ORDER BY a.id DESC OFFSET $1 LIMIT $2", offset, limit)


async def assignments_stats():
    async with _pool.acquire() as c:
        r = await c.fetchrow(
            "SELECT "
            " COUNT(*) FILTER (WHERE thanked_at IS NOT NULL) AS si, "
            " COUNT(*) FILTER (WHERE revoked) AS rev, "
            " COUNT(*) FILTER (WHERE NOT revoked AND thanked_at IS NULL "
            "   AND thanks_deadline IS NOT NULL AND thanks_deadline <= now()) AS no, "
            " COUNT(*) FILTER (WHERE NOT revoked AND thanked_at IS NULL "
            "   AND thanks_deadline > now()) AS attesa "
            "FROM assignments")
    return dict(r)


async def revoke(aid):
    async with _pool.acquire() as c:
        async with c.transaction():
            row = await c.fetchrow("SELECT * FROM assignments WHERE id=$1", aid)
            if not row:
                return None
            await c.execute("UPDATE assignments SET revoked=TRUE WHERE id=$1", aid)
            await c.execute("UPDATE lists SET status='free' WHERE id=$1", row["list_id"])
            await c.execute("UPDATE users SET next_available=NULL WHERE user_id=$1", row["user_id"])
            return row


async def stats():
    async with _pool.acquire() as c:
        su = list(config.SUPER_ADMINS)
        out = {}
        out["free"] = await c.fetchval("SELECT COUNT(*) FROM lists WHERE status='free'")
        out["assigned"] = await c.fetchval("SELECT COUNT(*) FROM lists WHERE status='assigned'")
        out["banned"] = await c.fetchval("SELECT COUNT(*) FROM users WHERE banned=TRUE")
        out["super"] = len(su)
        out["admins"] = (await c.fetchval(
            "SELECT COUNT(*) FROM admins WHERE user_id <> ALL($1::bigint[])", su)
            + await c.fetchval("SELECT COUNT(*) FROM admin_names"))
        out["users"] = await c.fetchval(
            "SELECT COUNT(*) FROM users WHERE user_id <> ALL($1::bigint[]) "
            "AND user_id NOT IN (SELECT user_id FROM admins) "
            "AND (username IS NULL OR lower(username) NOT IN "
            "     (SELECT lower(username) FROM admin_names))", su)
        return out


async def all_free_payloads():
    async with _pool.acquire() as c:
        rows = await c.fetch("SELECT id,kind,payload,label,added_at FROM lists WHERE status='free'")
        return [{**dict(r), "added_at": r["added_at"].isoformat()} for r in rows]


# ---- elenchi utenti: righe vere, il taglio avviene in Python ----
async def all_users_list(escludi):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT user_id, username, full_name, banned FROM users "
            "WHERE user_id <> ALL($1::bigint[]) "
            "AND user_id NOT IN (SELECT user_id FROM admins) "
            "AND (username IS NULL OR lower(username) NOT IN "
            "     (SELECT lower(username) FROM admin_names)) "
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
```
