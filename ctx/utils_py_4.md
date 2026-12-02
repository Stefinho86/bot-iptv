# utils.py — parte 4/6

```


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
```
