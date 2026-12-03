# handlers.py — cb_joke_act

```
@admin_router.callback_query(F.data.startswith("j:"))
async def cb_joke_act(cb: CallbackQuery, state: FSMContext):
    cosa = cb.data.split(":")[1]
    if cosa == "toggle":
        await cb.answer("Aggiornato")
        cur = await db.get_int("joke_on")
        await db.set_setting("joke_on", "0" if cur else "1")
        return await _edit(cb.message, await _joke_text(), await _joke_kb())
    if cosa == "prova":
        await cb.answer("Eccola")
        battuta = await _barzelletta()
        coda = _fmt(await db.get_setting("joke_testo"),
                    name=_esc(cb.from_user.first_name or "bello"))
        return await _edit(cb.message, f"{battuta}\n\n{coda}\n\n—————\n{await _joke_text()}",
                           await _joke_kb())
    if cosa == "testo":
        await cb.answer()
        await state.set_state(SetTxt.joke_testo)
        return await _edit(cb.message, "Mandami la frase finale della barzelletta.\n\n"
                                       "Segnaposto: <code>{name}</code> (nome di chi ha taggato)."
                                       + HINT, kb.nav("a:joke"))
    if cosa == "api":
        await cb.answer()
        await state.set_state(SetTxt.joke_api)
        return await _edit(cb.message,
                           "Mandami l'indirizzo di un servizio di battute <b>in italiano</b>, "
                           "oppure <code>-</code> per usare solo la riserva interna.\n\n"
                           "Formati accettati: campo <code>joke</code>, campo <code>jokes</code> "
                           "con elenco, o elenco diretto. Attuale predefinito: archivio "
                           "Battute.json." + HINT, kb.nav("a:joke"))
    await cb.answer("Azione sconosciuta", show_alert=True)

```
