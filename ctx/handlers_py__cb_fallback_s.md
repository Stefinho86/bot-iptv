# handlers.py — cb_fallback_s

```
@admin_router.callback_query(F.data.startswith("s:"))
async def cb_fallback_s(cb: CallbackQuery):
    await cb.answer("Azione non disponibile, riapri le impostazioni con /admin")

```
