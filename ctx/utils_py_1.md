# utils.py — parte 1/1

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


async def admin_menu():
    enabled = await db.get_int("enabled")
    return K(inline_keyboard=[
        [B(text="🎬 Ricevi una lista", callback_data="u:get")],
        [B(text="➕ Aggiungi lista", callback_data="a:add")],
        [B(text="📋 Liste libere", callback_data="a:free"), B(text="📤 Assegnazioni", callback_data="a:hist")],
        [B(text="👤 Cerca utente", callback_data="a:users"), B(text="↩️ Revoca", callback_data="a:revoca")],
        [B(text="📇 Elenco utenti", callback_data="lu:0"), B(text="🛡 Elenco admin", callback_data="a:alladmins")],
        [B(text="🚫 Utenti bannati", callback_data="lp:0")],
        [B(text="🖐 Ringraziamenti manuali", callback_data="a:man")],
        [B(text="➕ Aggiungi admin", callback_data="a:admin_add"), B(text="🗑 Rimuovi admin", callback_data="a:admin_del")],
        [B(text="🔁 Reset attesa", callback_data="a:reset"), B(text="⏳ Cooldown", callback_data="s:cool")],
        [B(text="⚙️ Impostazioni", callback_data="a:set"), B(text="📊 Statistiche", callback_data="a:stats")],
        [B(text="📦 Esporta", callback_data="a:exp"), B(text="📄 Log attività", callback_data="a:log")],
        [B(text="📖 Comandi", callback_data="a:comandi"), B(text="♻️ Ricarica bot", callback_data="a:reload")],
        [B(text="🔐 Riverifica admin", callback_data="a:verify"), B(text="🩺 Stato", callback_data="a:stato")],
        [B(text=("⚡ Bot ATTIVO — tocca per spegnere" if enabled
                 else "⛔ Bot SPENTO — tocca per accendere"),
           callback_data="a:toggle")],
    ])


def free_kinds():
    return K(inline_keyboard=[
        [B(text="🔗 Solo M3U", callback_data="a:freem3u")],
        [B(text="🌐 Solo Xtream", callback_data="a:freextream")],
        [B(text="📡 Solo Stalker", callback_data="a:freestalker")],
        [B(text="📚 Tutte", callback_data="a:freeall")],
        [B(text="⬅️ Indietro", callback_data="a:menu")],
        [B(text="🏠 Menu", callback_data="a:menu")],
    ])


def kinds():
    return K(inline_keyboard=[
        [B(text="🔗 Link M3U", callback_data="a:k:m3u")],
        [B(text="🌐 Xtream Codes", callback_data="a:k:xtream")],
        [B(text="📡 Stalker Portal", callback_data="a:k:stalker")],
        [B(text="📷 Aggiungi foto/txt", callback_data="a:k:bulk")],
        [B(text="⬅️ Indietro", callback_data="a:menu")],
        [B(text="🏠 Menu", callback_data="a:menu")],
    ])


def confirm(cid, back="a:add"):
    return K(inline_keyboard=[
        [B(text="🧪 TESTA E SALVA", callback_data=f"a:ok:{cid}")],
        [B(text="⬅️ Indietro", callback_data=back)],
        [B(text="🏠 Menu", callback_data="a:menu")],
        [B(text="❌ Annulla", callback_data="a:cancel")],
    ])


def doppione(cid, back="a:add"):
    return K(inline_keyboard=[
        [B(text="✅ AGGIUNGI COMUNQUE", callback_data=f"a:ok:{cid}")],
        [B(text="⬅️ Indietro", callback_data=back)],
        [B(text="🏠 Menu", callback_data="a:menu")],
        [B(text="❌ Annulla", callback_data="a:cancel")],
    ])


def force(cid, back="a:add"):
    return K(inline_keyboard=[
        [B(text="✅ INSERISCI UGUALMENTE", callback_data=f"a:force:{cid}")],
        [B(text="⬅️ Indietro", callback_data=back)],
        [B(text="🏠 Menu", callback_data="a:menu")],
        [B(text="❌ Annulla", callback_data="a:cancel")],
    ])


def multiplo(cid, back="a:add"):
    return K(inline_keyboard=[
        [B(text="✅ CONFERMA", callback_data=f"a:mok:{cid}")],
        [B(text="🔁 RICOMINCIA", callback_data=f"a:mredo:{cid}")],
        [B(text="⬅️ Indietro", callback_data=back)],
        [B(text="🏠 Menu", callback_data="a:menu")],
        [B(text="❌ Annulla", callback_data="a:cancel")],
    ])


def back():
    return K(inline_keyboard=[[B(text="⬅️ Indietro", callback_data="a:menu")],
                              [B(text="🏠 Menu", callback_data="a:menu")]])


def settings_kb(cooldown, proof, enabled, gonly, group_id, fascia):
    gid = group_id if group_id and group_id != "0" else "non impostato"
    return K(inline_keyboard=[
        [B(text=f"⏳ Attesa: {cooldown} giorni", callback_data="s:cool")],
        [B(text=f"👥 Gruppo: {gid}", callback_data="s:group")],
        [B(text="🔗 Link d'invito", callback_data="s:link")],
        [B(text=f"🖼 Foto di prova: {'ON' if proof else 'OFF'}", callback_data="s:proof")],
        [B(text=f"🚦 Filtro gruppo: {'ON' if gonly else 'OFF'}", callback_data="s:gonly")],
        [B(text=("⚡ Bot: ATTIVO" if enabled else "⛔ Bot: SPENTO"), callback_data="s:toggle")],
        [B(text=f"🌙 {fascia}", callback_data="a:orario")],
        [B(text="✏️ Frasi per l'utente", callback_data="a:frasi")],
        [B(text="⚖️ Punizione mancato ringraziamento", callback_data="a:pun")],
        [B(text="🤡 Barzellette sul tag", callback_data="a:joke")],
        [B(text="⬅️ Indietro", callback_data="a:menu")],
        [B(text="🏠 Menu", callback_data="a:menu")],
    ])


def user_row(uid, banned):
    return [B(text=("✅ Sblocca" if banned else "🚫 Banna"),
              callback_data=f"u:{'unban' if banned else 'ban'}:{uid}")]


def chat_url(uid, username=None):
    n = re.sub(r"[-9A-Za-z_]", "", username or "")[:32]
    if n:
        return f"https://t.me/{n}"
    return f"tg://user?id={uid}"


def open_row(uid, username=None):
    return B(text="💬 Apri chat", url=chat_url(uid, username))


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
