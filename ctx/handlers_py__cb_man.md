# handlers.py — cb_man

```
@admin_router.callback_query(F.data == "a:man")
async def cb_man(cb: CallbackQuery):
    await _man_utenti(cb, 0)

```
