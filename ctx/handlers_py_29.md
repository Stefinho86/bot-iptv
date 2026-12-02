# handlers.py — parte 29/58

```
    testo = await _fascia_testo()
    if avviso:
        testo = f"⚠️ {avviso}\n\n{testo}"
    await msg.answer(testo, reply_markup=await _fascia_kbd())

@admin_router.message(SetTxt.sil_da)
async def set_sil_da(msg: Message, state: FSMContext):
    await _salva_orario(msg, state, "silenzio_da")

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

async def _frasi_kb():
    righe = [[InlineKeyboardButton(text=etichetta, callback_data=f"f:{chiave}")]
             for chiave, (etichetta, _s, _k, _p, *_r) in FRASI.items()]
    righe.append([InlineKeyboardButton(text="⏱ Minuti per ringraziare",
                                       callback_data="f:min")])
    righe.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:set")])
    righe.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    return InlineKeyboardMarkup(inline_keyboard=righe)

async def _frasi_text():
    righe = ["<b>✏️ Frasi per l'utente</b>", "",
             "Questi sono i testi che il bot manda agli utenti. Tocca una frase per "
             "riscriverla.", "",
             "<b>Che cosa sono i segnaposto</b>",
             "I segnaposto sono i pezzi tra graffe, per esempio <code>{name}</code>. "
             "Il bot li sostituisce da solo al momento dell'invio: tu scrivi "
             "<code>{name}</code> e l'utente legge il suo nome. Servono perché la stessa "
             "frase va bene per tutti. <b>Non vanno tradotti né cancellati</b>: se li "
             "togli, quell'informazione sparisce dalla frase.", "",
             "<b>Legenda</b>",
```
