# utils.py — member_ok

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


```
