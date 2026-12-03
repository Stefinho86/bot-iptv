# db.py — revoke

```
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


```
