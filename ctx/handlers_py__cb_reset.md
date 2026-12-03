# handlers.py — cb_reset

```
@admin_router.callback_query(F.data == "a:reset")
async def cb_reset(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="reset")
    await _edit(cb.message, "A chi vuoi azzerare l'attesa? Mandami ID, @username "
                            "o inoltra un suo messaggio." + HINT, kb.nav("a:menu"))

```
