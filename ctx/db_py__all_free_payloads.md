# db.py — all_free_payloads

```
async def all_free_payloads():
    async with _pool.acquire() as c:
        rows = await c.fetch(
            "SELECT id,kind,payload,label,added_at,scadenza FROM lists WHERE status='free'")
        return [{**dict(r), "added_at": r["added_at"].isoformat(),
             "scadenza": r["scadenza"].isoformat() if r["scadenza"] else None} for r in rows]


# ---- elenchi utenti: righe vere, il taglio avviene in Python ----
```
