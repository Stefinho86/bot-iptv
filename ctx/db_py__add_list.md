# db.py — add_list

```
async def add_list(kind, payload, label, by):
    giorni = await get_int("lista_validita_giorni")
    scad = now() + dt.timedelta(days=giorni) if giorni > 0 else None
    async with _pool.acquire() as c:
        return await c.fetchval(
            "INSERT INTO lists(kind,payload,label,added_by,added_at,scadenza) "
            "VALUES($1,$2,$3,$4,$5,$6) RETURNING id",
            kind, json.dumps(payload, ensure_ascii=False), label, by, now(), scad)


```
