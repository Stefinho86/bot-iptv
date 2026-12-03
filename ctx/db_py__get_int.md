# db.py — get_int

```
async def get_int(key):
    try:
        return int(await get_setting(key))
    except (TypeError, ValueError):
        return int(DEFAULTS.get(key, "0"))


```
