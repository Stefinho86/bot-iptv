# db.py — assignments_stats

```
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


```
