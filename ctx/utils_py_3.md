# utils.py — parte 3/6

```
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
            if message.chat.type not in ("group", "supergroup"):
                return False
            user = message.from_user
            if not user or user.is_bot:
                return False
            gid = await db.get_group_id()
            if not gid or message.chat.id != gid:
                return False
            if await db.is_admin(user.id, user.username):
                return False
            if not await db.ultima_non_ringraziata(user.id):
                return False
            testo = message.text or message.caption or ""
            return await classificatore.classifica(message, bot, testo, True) == "ringraziamento"
        except Exception as e:
            print(f"Ringrazia: {type(e).__name__}: {e}")
            return False


def _nav(back):
    return [[B(text="⬅️ Indietro", callback_data=back)],
            [B(text="🏠 Menu", callback_data="a:menu")]]


def nav(back):
    return K(inline_keyboard=_nav(back))


def user_kb(days=None):
    return K(inline_keyboard=[[B(text="Ricevi una lista", callback_data="u:get")]])
```
