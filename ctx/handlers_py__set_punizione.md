# handlers.py — set_punizione

```
@admin_router.message(SetTxt.punizione)
async def set_punizione(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:pun"))
    if len(t) > 80:
        return await msg.answer("Tienilo sotto gli 80 caratteri: va dentro due frasi.",
                                reply_markup=kb.nav("a:pun"))
    await db.set_setting("punizione", t)
    await state.clear()
    await msg.answer(f"Punizione impostata: <b>{_esc(t)}</b>",
                     reply_markup=await _pun_kb())

```
