# handlers.py — cb_menu

```
@admin_router.callback_query(F.data == "a:menu")
async def cb_menu(cb: CallbackQuery, state: FSMContext):
    _pulisci(cb.from_user.id)
    await state.clear()
    await cb.answer()
    await _edit(cb.message, await _quadro(await db.stats()),
                await kb.admin_menu())

```
