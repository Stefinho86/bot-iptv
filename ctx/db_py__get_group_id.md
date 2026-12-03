# db.py — get_group_id

```
async def get_group_id():
    raw = (await get_setting("group_id") or "").strip()
    if raw and raw != "0":
        try:
            return int(raw)
        except ValueError:
            pass
    return config.GROUP_ID


```
