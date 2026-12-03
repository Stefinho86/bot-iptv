# handlers.py — set_joke_testo

```
@admin_router.message(SetTxt.joke_testo)
async def set_joke_testo(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:joke"))
    await db.set_setting("joke_testo", msg.html_text)
    await state.clear()
    await msg.answer("Frase finale aggiornata.", reply_markup=await _joke_kb())

```
