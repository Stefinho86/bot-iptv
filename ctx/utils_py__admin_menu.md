# utils.py — admin_menu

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


```
