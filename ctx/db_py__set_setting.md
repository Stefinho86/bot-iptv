# db.py — set_setting

```
async def set_setting(key, value):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO settings(key,value) VALUES($1,$2) "
                        "ON CONFLICT(key) DO UPDATE SET value=excluded.value", key, value)


```
