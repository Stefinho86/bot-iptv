# db.py — free_lists_kind

```
async def free_lists_kind(kind, offset, limit):
    async with _pool.acquire() as c:
        if kind:
            return await c.fetch(
                "SELECT id,kind,label,payload,added_at,scadenza FROM lists "
                "WHERE status='free' AND kind=$1 ORDER BY id ASC OFFSET $2 LIMIT $3",
                kind, offset, limit)
        return await c.fetch(
            "SELECT id,kind,label,payload,added_at,scadenza FROM lists "
            "WHERE status='free' ORDER BY id ASC OFFSET $1 LIMIT $2", offset, limit)


```
