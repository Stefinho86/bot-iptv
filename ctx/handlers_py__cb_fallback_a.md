# handlers.py — cb_fallback_a

```
@admin_router.callback_query(F.data.startswith("a:"))
async def cb_fallback_a(cb: CallbackQuery):
    await cb.answer("Azione non disponibile, riapri il pannello con /admin")

```
