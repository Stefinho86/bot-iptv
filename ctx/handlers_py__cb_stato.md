# handlers.py — cb_stato

```
@admin_router.callback_query(F.data == "a:stato")
async def cb_stato(cb: CallbackQuery, bot: Bot):
    await cb.answer()
    await _edit(cb.message, await _stato_text(cb.message, bot),
                await kb.admin_menu())

```
