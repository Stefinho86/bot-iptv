# handlers.py — cb_orario

```
@admin_router.callback_query(F.data == "a:orario")
async def cb_orario(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await _mostra_fascia(cb.message, edit=True)

```
