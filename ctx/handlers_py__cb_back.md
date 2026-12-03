# handlers.py — cb_back

```
@admin_router.callback_query(F.data.startswith("a:b:"))
async def cb_back(cb: CallbackQuery, state: FSMContext):
    dest = cb.data.split(":", 2)[2]
    await cb.answer("Indietro")
    if dest == "menu":
        _pulisci(cb.from_user.id)
        await state.clear()
        return await _edit(cb.message, await _quadro(await db.stats()),
                           await kb.admin_menu())
    if dest == "kinds":
        _pulisci(cb.from_user.id)
        await state.clear()
        return await _edit(cb.message, "Che tipo di lista vuoi inserire?", kb.kinds())
    if dest == "set":
        await state.clear()
        return await _edit(cb.message, "Impostazioni", await _settings_kb())
    if dest == "hist":
        await state.clear()
        return await _hist(cb.message, edit=True)
    if dest == "xserver":
        d = await state.get_data()
        d.pop("server", None)
        d.pop("username", None)
        await state.set_data(d)
        await state.set_state(Add.x_server)
        testo = ("Mandami indirizzo e porta del pannello.\n\n"
                 "Esempio: <code>http://host:8080</code>")
        return await _edit(cb.message, testo + HINT, kb.nav("a:add"))
    if dest == "xuser":
        d = await state.get_data()
        if not d.get("server"):
            await state.set_state(Add.x_server)
            testo = ("Prima l'indirizzo del pannello, poi l'utente.\n\n"
                     "Esempio: <code>http://host:8080</code>")
            return await _edit(cb.message, testo + HINT, kb.nav("a:add"))
        await state.set_state(Add.x_user)
        return await _edit(cb.message, "Ora l'utente." + HINT, kb.nav("a:b:xserver"))
    if dest == "sportal":
        d = await state.get_data()
        d.pop("portal", None)
        await state.set_data(d)
        await state.set_state(Add.s_portal)
        testo = ("Mandami indirizzo e porta del portale.\n\n"
                 "Esempio: <code>http://host:8080/c/</code>")
        return await _edit(cb.message, testo + HINT, kb.nav("a:add"))
    if dest in PROMPT:
        _pulisci(cb.from_user.id)
        passo, testo = PROMPT[dest]
        await state.update_data(kind=dest)
        await state.set_state(passo)
        return await _edit(cb.message, testo + HINT, kb.nav("a:add"))
    _pulisci(cb.from_user.id)
    await state.clear()
    await _edit(cb.message, "Che tipo di lista vuoi inserire?", kb.kinds())

```
