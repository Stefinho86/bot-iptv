# handlers.py — cb_frase

```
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

    SetTxt.welcome, SetTxt.consegna, SetTxt.richiesta, SetTxt.ok, SetTxt.ko,
    SetTxt.deny, SetTxt.not_member, SetTxt.nolist, SetTxt.broken,
    SetTxt.privato, SetTxt.reclamo))
```
