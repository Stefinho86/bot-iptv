# utils.py — parte 2/3

```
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
    n = re.sub(r"[^A-Za-z0-9_]", "", username or "")[:32]
    if n:
        return f"https://t.me/{n}"
    return f"tg://user?id={uid}"


def open_row(uid, username=None):
    return B(text="💬 Apri chat", url=chat_url(uid, username))
```
