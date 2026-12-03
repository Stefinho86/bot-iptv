# handlers.py — cb_free_page

```
@admin_router.callback_query(F.data.startswith("a:fp:"))
async def cb_free_page(cb: CallbackQuery):
    await cb.answer()
    _, _, k, page = cb.data.split(":")
    await _show_free(cb, None if k == "all" else k, int(page))

```
