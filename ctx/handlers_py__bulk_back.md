# handlers.py — bulk_back

```
@admin_router.callback_query(F.data.startswith("a:ball:"))
async def bulk_back(cb: CallbackQuery):
    cid = cb.data.split(":")[2]
    await cb.answer()
    if cid not in BULK:
        return await cb.answer("Riepilogo scaduto", show_alert=True)
    testo, kbd = _bulk_summary(cid)
    await _mostra(cb, testo, kbd)

```
