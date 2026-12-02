# utils.py — parte 2/6

```
            if user.id == ANON_ID:
                if not sc:
                    return False
                return await anon_is_admin(sc.id)
            return await db.is_admin(user.id, user.username)
        except Exception as e:
            print(f"IsAdmin: {type(e).__name__}: {e}")
            return False


class AnonUnverified(BaseFilter):
    async def __call__(self, event) -> bool:
        try:
            user, sc, chat = _event_parts(event)
            if not user or user.id != ANON_ID or not sc:
                return False
            gid = await db.get_group_id()
            if gid and sc.id != gid:
                return False
            return not await anon_is_admin(sc.id)
        except Exception:
            return False


async def is_admin_event(event) -> bool:
    return await IsAdmin()(event)


async def is_admin_cb(cb) -> bool:
    try:
        if cb.from_user.id == ANON_ID:
            if not cb.message:
                return False
            return await anon_is_admin(cb.message.chat.id)
        return await db.is_admin(cb.from_user.id, cb.from_user.username)
    except Exception as e:
        print(f"is_admin_cb: {type(e).__name__}: {e}")
        return False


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

```
