# db.py — count_assignments

```
async def count_assignments(filtro="all"):
    cond = _FILTRI.get(filtro, _FILTRI["all"])
    async with _pool.acquire() as c:
        return await c.fetchval(
            f"SELECT COUNT(*) FROM assignments WHERE {cond}", now())


```
