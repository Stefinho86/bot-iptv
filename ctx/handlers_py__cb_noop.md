# handlers.py — cb_noop

```
@page_router.callback_query(F.data == "a:noop")
@admin_router.callback_query(F.data == "a:noop")
async def cb_noop(cb: CallbackQuery):
    await _esito(cb, None)

```
