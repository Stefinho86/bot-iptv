# handlers.py — parte 34/56

```
@admin_router.callback_query(F.data == "a:joke")
async def cb_joke(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, await _joke_text(), await _joke_kb())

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

@admin_router.message(SetTxt.joke_testo)
async def set_joke_testo(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:joke"))
    await db.set_setting("joke_testo", msg.html_text)
    await state.clear()
    await msg.answer("Frase finale aggiornata.", reply_markup=await _joke_kb())

@admin_router.message(SetTxt.joke_api)
async def set_joke_api(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if t and t != "-" and not t.startswith("http"):
        return await msg.answer("Serve un indirizzo che inizi con http, oppure <code>-</code>.",
                                reply_markup=kb.nav("a:joke"))
    await db.set_setting("joke_api", "" if t == "-" else t)
    await state.clear()
    await msg.answer("Servizio aggiornato." if t != "-" else "Uso solo la riserva interna.",
                     reply_markup=await _joke_kb())

# ==================== COMANDI ELENCO ====================
@admin_router.message(Command("elenco"))
```
