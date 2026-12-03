# db.py — log

```
async def log(actor, action, detail=""):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO logs(ts,actor,action,detail) VALUES($1,$2,$3,$4)",
                        now(), actor, action, detail)


```
