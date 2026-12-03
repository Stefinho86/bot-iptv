# handlers.py — resolve_uid

```
async def resolve_uid(bot, text):
    text = (text or "").strip()
    if not text:
        return None
    if text.lstrip("-").isdigit():
        return int(text)
    name = text.lstrip("@").strip()
    if not name:
        return None
    uid = await db.find_by_username(name)
    if uid:
        return uid
    try:
        chat = await bot.get_chat("@" + name)
        return chat.id
    except Exception:
        pass
    righe = await db.find_users(name)
    if len(righe) == 1:
        return righe[0]["user_id"]
    return None

```
