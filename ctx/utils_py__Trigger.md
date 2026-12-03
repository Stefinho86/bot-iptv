# utils.py — Trigger

```
class Trigger(BaseFilter):
    """Il bot è chiamato: tag esplicito, risposta a un suo messaggio, o chat
    privata. Guarda sia entities sia caption_entities, e non esplode su
    inoltri da canale o admin anonimi."""

    async def __call__(self, message: Message, bot) -> bool:
        if message.chat.type == "private":
            return True

        rip = getattr(message, "reply_to_message", None)
        autore = getattr(rip, "from_user", None) if rip else None
        if autore is not None and autore.id == bot.id:
            return True

        testo = message.text or message.caption or ""
        ent = list(getattr(message, "entities", None) or [])
        ent += list(getattr(message, "caption_entities", None) or [])
        if not ent or not testo:
            return False

        try:
            mio = (await bot.me()).username.lower()
        except Exception:
            return False

        for e in ent:
            if e.type != "mention":
                continue
            frag = testo[e.offset:e.offset + e.length].lstrip("@").lower()
            if frag == mio:
                return True
        return False


```
