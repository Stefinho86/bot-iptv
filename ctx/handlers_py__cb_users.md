# handlers.py — cb_users

```
@admin_router.callback_query(F.data == "a:users")
async def cb_users(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="utenti")
    await _edit(cb.message, "Chi vuoi cercare? Mandami ID o @username." + HINT,
                kb.nav("a:menu"))

```
