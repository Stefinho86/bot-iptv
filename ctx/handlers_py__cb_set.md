# handlers.py — cb_set

```
@admin_router.callback_query(F.data == "a:set")
async def cb_set(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, "Impostazioni", await _settings_kb())

```
