# handlers.py — cb_hist

```
@admin_router.callback_query(F.data == "a:hist")
async def cb_hist(cb: CallbackQuery):
    await cb.answer()
    await _hist(cb.message, "all", 0, edit=True)


```
