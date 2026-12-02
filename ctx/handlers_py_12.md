# handlers.py — parte 12/23

```
@admin_router.callback_query(F.data == "o:da")
async def cb_orario_da(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    _acceso, da, _a = await orario.impostazioni()
    await state.set_state(SetTxt.sil_da)
    await _edit(cb.message, f"Inizio della fascia. Attuale: <b>{da}</b>\n\n"
                            f"Mandami l'ora nel formato <code>00:00</code> (ora di Roma)." + HINT,
                kb.nav("a:orario"))

@admin_router.callback_query(F.data == "o:a")
async def cb_orario_a(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    _acceso, _da, a = await orario.impostazioni()
    await state.set_state(SetTxt.sil_a)
    await _edit(cb.message, f"Fine della fascia. Attuale: <b>{a}</b>\n\n"
                            f"Mandami l'ora nel formato <code>07:00</code> (ora di Roma)." + HINT,
                kb.nav("a:orario"))

@admin_router.callback_query(F.data.startswith("o:f:"))
async def cb_orario_flag(cb: CallbackQuery):
    chiave = (cb.data or "").split(":", 2)[2]
    if chiave not in orario.CHIAVI:
        return await cb.answer("Voce sconosciuta", show_alert=True)
    cur = await db.get_int(chiave)
    await db.set_setting(chiave, "0" if cur else "1")
    await db.log(cb.from_user.id, "silenzio",
                 f"{chiave} {'spento' if cur else 'acceso'}")
    await cb.answer("Spento" if cur else "Acceso")
    await _mostra_fascia(cb.message, edit=True)

async def _salva_orario(msg, state, chiave):
    valore = orario.normalizza(msg.text or "")
    if not valore:
        return await msg.answer("Orario non valido. Formato: 00:00",
                                reply_markup=kb.nav("a:orario"))
    await db.set_setting(chiave, valore)
    await state.clear()
    acceso, da, a = await orario.impostazioni()
    avviso = orario._valida(da, a)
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
             "<code>{name}</code> → nome dell'utente",
             "<code>{bot}</code> → @ del bot",
             "<code>{days}</code> → giorni di attesa",
             "<code>{minuti}</code> → minuti per ringraziare",
             "<code>{group}</code> → link del gruppo",
             "<code>{when}</code> → data e ora della prossima lista",
             "<code>{left}</code> → tempo che manca",
             "<code>{link}</code> → link d'invito al gruppo", "",
             "Ogni frase accetta solo i suoi segnaposto: quelli elencati quando la apri. "
             "Una graffa scritta male o un segnaposto inesistente non blocca l'invio: "
             "resta stampato così com'è e te ne accorgi subito.", "",
             "Il messaggio di punizione per il ringraziamento mancante non è qui: si "
             "imposta da Impostazioni → ⚖️ Punizione mancato ringraziamento.", ""]
    for chiave, (etichetta, _s, _k, segnaposto, *_r) in FRASI.items():
        righe.append(f"{etichetta} → <code>{segnaposto}</code>")
    return "\n".join(righe)

@admin_router.callback_query(F.data == "a:frasi")
async def cb_frasi(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, await _frasi_text(), await _frasi_kb())

@admin_router.callback_query(F.data.startswith("f:"))
async def cb_frase(cb: CallbackQuery, state: FSMContext):
    chiave = cb.data.split(":")[1]
    if chiave == "min":
        await cb.answer()
        attuale = await db.get_int("thanks_min")
        await state.set_state(SetTxt.minuti)
        await _edit(cb.message, f"Minuti a disposizione per ringraziare: <b>{attuale}</b>.\n\n"
                                f"Mandami il nuovo numero." + HINT, kb.nav("a:frasi"))
        return
    voce = FRASI.get(chiave)
    if not voce:
        return await cb.answer("Frase non valida", show_alert=True)
    etichetta, stato, setting, segnaposto, *significati = voce
    legenda = "\n".join(f"<code>{s}</code> → {m}"
                        for s, m in zip(segnaposto.split(), significati))
    await cb.answer()
    attuale = _esc(await db.get_setting(setting))
    await state.set_state(stato)
    await _edit(cb.message, f"<b>{etichetta}</b>\n\n<b>Attuale</b>\n{attuale}\n\n"
                            f"<b>Segnaposto che puoi usare</b>\n{legenda}\n\n"
                            f"Sono pezzi che il bot riempie da solo: lasciali tra graffe, "
                            f"spostali o togli quelli che non ti servono.\n"
                            f"Mandami il nuovo testo." + HINT, kb.nav("a:frasi"))

@admin_router.message(StateFilter(
    SetTxt.welcome, SetTxt.consegna, SetTxt.richiesta, SetTxt.ok, SetTxt.ko,
    SetTxt.deny, SetTxt.not_member, SetTxt.nolist, SetTxt.broken,
```
