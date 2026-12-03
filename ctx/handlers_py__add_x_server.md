# handlers.py — add_x_server

```
@admin_router.message(Add.x_server, F.text)
async def add_x_server(msg: Message, state: FSMContext):
    testo = msg.text or ""
    fatte = _parse_xtream(testo)
    if len(fatte) > 1:
        return await _mostra_multiplo(msg, state, "xtream", fatte)
    if len(fatte) == 1:
        return await _ask_confirm(msg, state, fatte[0])
    s = testo.strip()
    if not s.startswith("http"):
        s = "http://" + s
    if not re.match(r"^https?://[^\s/]+", s):
        return await msg.answer("Indirizzo non valido. Esempio: http://host:8080",
                                reply_markup=kb.nav("a:add"))
    await state.update_data(server=s.rstrip("/"))
    await state.set_state(Add.x_user)
    await msg.answer("Ora l'utente.", reply_markup=kb.nav("a:b:xserver"))

```
