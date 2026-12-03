# handlers.py — cb_alladmins

```
@admin_router.callback_query(F.data == "a:alladmins")
async def cb_alladmins(cb: CallbackQuery):
    await cb.answer()
    await _show_admins(cb)

```
