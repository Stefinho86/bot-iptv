# handlers.py — set_frase

```
@admin_router.message(StateFilter(
async def set_frase(msg: Message, state: FSMContext):
    stato = await state.get_state()
    setting = None
    for _chiave, (_e, s, k, *_r) in FRASI.items():
        if s.state == stato:
            setting = k
            break
    if not setting:
        await state.clear()
        return await msg.answer("Frase non riconosciuta, riapri le impostazioni.",
                                reply_markup=await kb.admin_menu())
    if not (msg.text or "").strip():
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:frasi"))
    await db.set_setting(setting, msg.html_text)
    await state.clear()
    await msg.answer("Frase aggiornata.", reply_markup=await _frasi_kb())

```
