# db.py — ultima_non_ringraziata

```
async def ultima_non_ringraziata(uid):
    """Ultima consegna ancora senza ringraziamento, anche se il tempo è scaduto."""
    async with _pool.acquire() as c:
        return await c.fetchrow(
            "SELECT a.*, l.kind FROM assignments a LEFT JOIN lists l ON l.id=a.list_id "
            "WHERE a.user_id=$1 AND a.revoked=FALSE AND a.thanked_at IS NULL "
            "AND a.thanks_deadline IS NOT NULL ORDER BY a.id DESC LIMIT 1", uid)


```
