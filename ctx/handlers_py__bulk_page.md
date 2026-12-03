# handlers.py — bulk_page

```
@admin_router.callback_query(F.data.startswith("a:bpg:"))
async def bulk_page(cb: CallbackQuery):
    _, _, cid, page = cb.data.split(":")
    await cb.answer()
    if cid not in BULK:
        return await cb.answer("Riepilogo scaduto", show_alert=True)
    testo, kbd = _bulk_page(cid, int(page))
    await _mostra(cb, testo, kbd)

```
