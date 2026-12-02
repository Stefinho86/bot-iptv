# db.py — parte 8/12

```

async def assign(lid, uid, expires_at, thanks_deadline=None):
    """Prende la lista solo se è ancora libera. None se qualcuno l'ha già presa."""
    async with _pool.acquire() as c:
        async with c.transaction():
            preso = await c.fetchval(
                "UPDATE lists SET status='assigned' WHERE id=$1 AND status='free' RETURNING id", lid)
            if not preso:
                return None
            return await c.fetchval(
                "INSERT INTO assignments(list_id,user_id,assigned_at,expires_at,thanks_deadline) "
                "VALUES($1,$2,$3,$4,$5) RETURNING id",
                lid, uid, now(), expires_at, thanks_deadline)


async def get_assignment(aid):
    async with _pool.acquire() as c:
        return await c.fetchrow("SELECT * FROM assignments WHERE id=$1", aid)


async def pending_thanks(uid):
    async with _pool.acquire() as c:
        return await c.fetchrow(
            "SELECT a.*, l.kind FROM assignments a LEFT JOIN lists l ON l.id=a.list_id "
            "WHERE a.user_id=$1 AND a.revoked=FALSE AND a.thanked_at IS NULL "
            "AND a.thanks_deadline IS NOT NULL AND a.thanks_deadline > $2 "
            "ORDER BY a.id DESC LIMIT 1", uid, now())


async def ultima_non_ringraziata(uid):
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


```
