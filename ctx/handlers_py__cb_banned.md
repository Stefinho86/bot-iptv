# handlers.py — cb_banned

```
@page_router.callback_query(F.data == "a:banned")
@admin_router.callback_query(F.data == "a:banned")
async def cb_banned(cb: CallbackQuery):
    await _apri_bannati(cb, 0)

```
