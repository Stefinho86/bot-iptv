# db.py — mark_thanked

```
async def mark_thanked(uid):
    async with _pool.acquire() as c:
        return await c.fetchval(
            "UPDATE assignments SET thanked_at=$2 WHERE id = ("
            "  SELECT id FROM assignments WHERE user_id=$1 AND revoked=FALSE "
            "  AND thanked_at IS NULL AND thanks_deadline IS NOT NULL "
            "  ORDER BY id DESC LIMIT 1) RETURNING id", uid, now())


```
