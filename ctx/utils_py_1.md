# utils.py — parte 1/3

```
import re
import time

from aiogram.filters import BaseFilter
from aiogram.types import Message
from aiogram.types import InlineKeyboardMarkup as K, InlineKeyboardButton as B

import classificatore
import db

ANON_ID = 1087968824

_TOKEN_TTL = 600
_TOKENS = {}


def new_token(chat_id):
    import secrets
    adesso = time.time()
    for t, (_cid, exp) in list(_TOKENS.items()):
        if exp <= adesso:
            _TOKENS.pop(t, None)
    t = secrets.token_urlsafe(9)
    _TOKENS[t] = (chat_id, adesso + _TOKEN_TTL)
    return t


def pop_token(t):
    item = _TOKENS.pop(t, None)
    if not item:
        return None
    chat_id, exp = item
    return chat_id if exp > time.time() else None


def _event_parts(event):
    msg = event if isinstance(event, Message) else getattr(event, "message", None)
    user = getattr(event, "from_user", None)
    sc = getattr(msg, "sender_chat", None) if msg else None
    chat = getattr(msg, "chat", None) if msg else None
    return user, sc, chat


async def anon_is_admin(chat_id) -> bool:
    try:
        uid = await db.get_anon_verified(chat_id)
        if not uid:
            return False
        return await db.is_admin(uid)
    except Exception as e:
        print(f"anon_is_admin: {type(e).__name__}: {e}")
        return False


class IsAdmin(BaseFilter):
    async def __call__(self, event) -> bool:
        try:
            user, sc, chat = _event_parts(event)
            if not user:
                return False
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


class NotCommand(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        t = message.text or message.caption or ""
        return not t.startswith("/")


class Ringrazia(BaseFilter):
    """Messaggio di ringraziamento vero. Le precondizioni sono le stesse di
    prima, ma la decisione finale la prende il classificatore: così un
    "ciao @bot mi dai una lista" non viene scambiato per un grazie.

    Usa ultima_non_ringraziata, non pending_thanks: così vale anche il grazie
    arrivato dopo la scadenza, che pending_thanks scarterebbe."""

    async def __call__(self, message: Message, bot) -> bool:
        try:
```
