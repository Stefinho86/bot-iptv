# db.py — assignments_page

```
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

```
