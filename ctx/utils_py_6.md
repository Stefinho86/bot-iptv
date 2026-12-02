# utils.py — parte 6/6

```


async def member_ok(bot, uid):
    if await db.get_int("group_only") == 0:
        return True
    gid = await db.get_group_id()
    if gid == 0:
        print("member_ok: group_id non impostato, filtro gruppo ignorato")
        return True
    m = None
    for _ in range(2):
        try:
            m = await bot.get_chat_member(gid, uid)
            break
        except Exception as e:
            print(f"member_ok: {type(e).__name__}: {e}")
    if m is None:
        return True
    if m.status in ("creator", "administrator", "member"):
        return True
    return bool(m.status == "restricted" and getattr(m, "is_member", False))


async def not_member_text():
    txt = await db.get_setting("not_member")
    link = (await db.get_setting("group_link") or "").strip()
    out = txt.replace("{link}", link).strip()
    if link and link not in txt:
        out += f"\n\n{link}"
    return out


async def join_kb():
    link = (await db.get_setting("group_link") or "").strip()
    if not link:
        return None
    return K(inline_keyboard=[[B(text="Entra nel gruppo", url=link)]])
```
