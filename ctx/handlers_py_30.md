# handlers.py — parte 30/56

```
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
