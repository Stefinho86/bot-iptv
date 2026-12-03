# handlers.py — add_x_pass

```
@admin_router.message(Add.x_pass, F.text)
async def add_x_pass(msg: Message, state: FSMContext):
    p = (msg.text or "").strip()
    if not p or " " in p:
        return await msg.answer("Password non valida: niente spazi.",
                                reply_markup=kb.nav("a:b:xuser"))
    d = await state.get_data()
    if not d.get("server") or not d.get("username"):
        await state.set_state(Add.x_server)
        return await msg.answer("Dati incompleti: rimandami indirizzo, utente e password.",
                                reply_markup=kb.nav("a:add"))
    item = {"kind": "xtream", "label": d["server"],
            "payload": {"server": d["server"], "username": d["username"],
                        "password": p}}
    await _ask_confirm(msg, state, item)

```
