# utils.py — not_member_text

```
async def not_member_text():
    txt = await db.get_setting("not_member")
    link = (await db.get_setting("group_link") or "").strip()
    out = txt.replace("{link}", link).strip()
    if link and link not in txt:
        out += f"\n\n{link}"
    return out


```
