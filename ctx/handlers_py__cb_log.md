# handlers.py — cb_log

```
@admin_router.callback_query(F.data == "a:log")
async def cb_log(cb: CallbackQuery):
    await cb.answer()
    await _manda_log(cb.message)


# ==================== INSERIMENTO LISTE ====================
```
