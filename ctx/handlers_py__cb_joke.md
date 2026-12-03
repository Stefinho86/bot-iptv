# handlers.py — cb_joke

```
@admin_router.callback_query(F.data == "a:joke")
async def cb_joke(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, await _joke_text(), await _joke_kb())

```
