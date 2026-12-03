# db.py — set_thanked

```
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
