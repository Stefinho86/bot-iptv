# classificatore.py — _menziona

```
async def _menziona(msg, bot, testo):
    ent = msg.entities or msg.caption_entities or []
    if not ent:
        return False
    try:
        mio = (await bot.me()).username.lower()
    except Exception:
        return False
    for e in ent:
        if e.type == "mention":
            frammento = testo[e.offset:e.offset + e.length].lstrip("@").lower()
            if frammento == mio:
                return True
    return False


```
