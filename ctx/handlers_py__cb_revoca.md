# handlers.py — cb_revoca

```
@admin_router.callback_query(F.data == "a:revoca")
async def cb_revoca(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="revoca")
    await _edit(cb.message, "Quale assegnazione vuoi revocare? Mandami il numero "
                            "(lo trovi in Assegnazioni)." + HINT, kb.nav("a:menu"))

```
