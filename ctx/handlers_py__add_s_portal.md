# handlers.py — add_s_portal

```
@admin_router.message(Add.s_portal, F.text)
async def add_s_portal(msg: Message, state: FSMContext):
    testo = msg.text or ""
    fatte = _parse_stalker(testo)
    if len(fatte) > 1:
        return await _mostra_multiplo(msg, state, "stalker", fatte)
    if len(fatte) == 1:
        return await _ask_confirm(msg, state, fatte[0])
    s = testo.strip()
    if not s.startswith("http"):
        s = "http://" + s
    if not re.match(r"^https?://[^\s/]+", s):
        return await msg.answer("Indirizzo non valido. Esempio: http://host:8080/c/",
                                reply_markup=kb.nav("a:add"))
    await state.update_data(portal=s.rstrip("/"))
    await state.set_state(Add.s_mac)
    await msg.answer("Ora il MAC address.\n\nEsempio: <code>00:1A:79:12:34:56</code>",
                     reply_markup=kb.nav("a:b:sportal"))

```
