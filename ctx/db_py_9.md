# db.py — parte 9/12

```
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
```
