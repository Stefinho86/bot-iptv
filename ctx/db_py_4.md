# db.py — parte 4/5

```
    """Ultima consegna ancora senza ringraziamento, anche se il tempo è scaduto."""
    async with _pool.acquire() as c:
        return await c.fetchrow(
            "SELECT a.*, l.kind FROM assignments a LEFT JOIN lists l ON l.id=a.list_id "
            "WHERE a.user_id=$1 AND a.revoked=FALSE AND a.thanked_at IS NULL "
            "AND a.thanks_deadline IS NOT NULL ORDER BY a.id DESC LIMIT 1", uid)


async def mark_thanked(uid):
    async with _pool.acquire() as c:
        return await c.fetchval(
            "UPDATE assignments SET thanked_at=$2 WHERE id = ("
            "  SELECT id FROM assignments WHERE user_id=$1 AND revoked=FALSE "
            "  AND thanked_at IS NULL AND thanks_deadline IS NOT NULL "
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


async def count_assignments(filtro="all"):
    cond = _FILTRI.get(filtro, _FILTRI["all"])
    async with _pool.acquire() as c:
        return await c.fetchval(
            f"SELECT COUNT(*) FROM assignments WHERE {cond}", now())


async def assignments_page(offset, limit, filtro="all"):
    cond = _FILTRI.get(filtro, _FILTRI["all"])
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT a.*, l.kind, l.label, u.username, u.full_name FROM assignments a "
            "JOIN lists l ON l.id=a.list_id LEFT JOIN users u ON u.user_id=a.user_id "
            f"WHERE {cond} ORDER BY a.assigned_at DESC, a.id DESC OFFSET $2 LIMIT $3",
            now(), offset, limit)


_FILTRI = {
    "all": "($1::timestamptz IS NOT NULL)",
    "attesa": ("NOT revoked AND thanked_at IS NULL AND thanks_deadline IS NOT NULL "
               "AND thanks_deadline > $1"),
    "ok": "($1::timestamptz IS NOT NULL) AND thanked_at IS NOT NULL",
    "ko": ("NOT revoked AND thanked_at IS NULL AND thanks_deadline IS NOT NULL "
           "AND thanks_deadline <= $1"),
    "rev": "($1::timestamptz IS NOT NULL) AND revoked",
}

async def assignments_stats():
    async with _pool.acquire() as c:
        row = await c.fetchrow(
            "SELECT COUNT(*) AS si, "
            "COUNT(*) FILTER (WHERE revoked) AS rev, "
            "COUNT(*) FILTER (WHERE NOT revoked AND thanked_at IS NULL "
            " AND thanks_deadline IS NOT NULL AND thanks_deadline <= $1) AS no, "
            "COUNT(*) FILTER (WHERE NOT revoked AND thanked_at IS NULL "
            " AND thanks_deadline IS NOT NULL AND thanks_deadline > $1) AS attesa "
            "FROM assignments", now())
        return dict(row)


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
        rows = await c.fetch(
            "SELECT id,kind,payload,label,added_at,scadenza FROM lists WHERE status='free'")
        return [{**dict(r), "added_at": r["added_at"].isoformat(),
             "scadenza": r["scadenza"].isoformat() if r["scadenza"] else None} for r in rows]


# ---- elenchi utenti: righe vere, il taglio avviene in Python ----
async def all_users_list(escludi):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT user_id, username, full_name, banned FROM users "
            "WHERE user_id <> ALL($1::bigint[]) "
            "AND user_id NOT IN (SELECT user_id FROM admins) "
            "AND (username IS NULL OR lower(username) NOT IN "
            "     (SELECT lower(username) FROM admin_names)) "
```
