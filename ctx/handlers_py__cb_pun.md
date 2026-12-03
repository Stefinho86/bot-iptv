# handlers.py — cb_pun

```
@admin_router.callback_query(F.data == "a:pun")
async def cb_pun(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, await _pun_text(), await _pun_kb())

```
