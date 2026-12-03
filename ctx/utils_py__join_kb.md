# utils.py — join_kb

```
async def join_kb():
    link = (await db.get_setting("group_link") or "").strip()
    if not link:
        return None
    return K(inline_keyboard=[[B(text="Entra nel gruppo", url=link)]])
```
