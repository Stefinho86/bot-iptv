# handlers.py — add_m3u

```
@admin_router.message(Add.m3u, F.text)
async def add_m3u(msg: Message, state: FSMContext):
    fatte = _parse_m3u(msg.text)
    if len(fatte) > 1:
        return await _mostra_multiplo(msg, state, "m3u", fatte)
    if len(fatte) == 1:
        return await _ask_confirm(msg, state, fatte[0])
    await msg.answer("Serve un link che inizi con http. Riprova o /annulla.",
                     reply_markup=kb.nav("a:add"))

```
