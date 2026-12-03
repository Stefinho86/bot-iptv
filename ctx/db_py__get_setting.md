# db.py — get_setting

```
async def get_setting(key):
    async with _pool.acquire() as c:
        val = await c.fetchval("SELECT value FROM settings WHERE key=$1", key)
    return val if val is not None else DEFAULTS.get(key, "")


```
