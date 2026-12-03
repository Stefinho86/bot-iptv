# handlers.py — set_sil_a

```
@admin_router.message(SetTxt.sil_a)
async def set_sil_a(msg: Message, state: FSMContext):
    await _salva_orario(msg, state, "silenzio_a")

# ==================== FRASI PER L'UTENTE ====================
FRASI = {
    "wel": ("👋 Benvenuto", SetTxt.welcome, "welcome", "{name} {days}",
            "nome dell'utente", "giorni di attesa"),
    "cons": ("🎬 Consegna lista", SetTxt.consegna, "ph_consegna", "{name} {days} {bot}",
             "nome dell'utente", "giorni", "@ del bot"),
    "rich": ("⏱ Richiesta ringraziamento", SetTxt.richiesta, "ph_richiesta",
             "{name} {minuti} {bot} {group}", "nome", "minuti a disposizione",
             "@ del bot", "link del gruppo"),
    "ok": ("🙏 Ringraziamento ricevuto", SetTxt.ok, "ph_ok", "{name} {bot}",
           "nome dell'utente", "@ del bot"),
    "ko": ("❌ Ringraziamento mancato", SetTxt.ko, "ph_ko", "{name} {bot}",
           "nome dell'utente", "@ del bot"),
    "deny": ("⏳ Rifiuto per attesa", SetTxt.deny, "deny_text", "{name} {when} {left}",
             "nome", "data e ora della prossima lista", "tempo che manca"),
    "blk": ("⛔ Blocco non membro", SetTxt.not_member, "not_member", "{link}",
            "link d'invito al gruppo"),
    "nolist": ("📭 Nessuna lista disponibile", SetTxt.nolist, "no_lists", "{name}",
               "nome dell'utente"),
    "broken": ("🛠 Liste tutte rotte", SetTxt.broken, "broken_all", "{name}",
               "nome dell'utente"),
    "priv": ("🍿 Invito in privato", SetTxt.privato, "ph_privato", "{name}",
             "nome dell'utente"),
    "recl": ("🔧 Reclamo lista rotta", SetTxt.reclamo, "ph_reclamo", "{name} {bot}",
             "nome dell'utente", "@ del bot"),
}

```
