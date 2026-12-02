# utils.py — parte 1/6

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
```
