# handlers.py — cb_admin_del

```
@admin_router.callback_query(F.data == "a:admin_del")
async def cb_admin_del(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="admin_del")
    await _edit(cb.message, "Chi vuoi rimuovere dagli amministratori? Mandami ID, @username "
                            "o inoltra un suo messaggio." + HINT, kb.nav("a:menu"))

```
