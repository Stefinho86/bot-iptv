# handlers.py — cb_stats

```
@admin_router.callback_query(F.data == "a:stats")
async def cb_stats(cb: CallbackQuery):
    await cb.answer()
    await _edit(cb.message, await _statistiche_text(), kb.nav("a:menu"))

```
