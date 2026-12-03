# handlers.py — cb_fallback_o

```
@admin_router.callback_query(F.data.startswith("o:"))
async def cb_fallback_o(cb: CallbackQuery):
    await cb.answer("Voce non disponibile, riapri con /orario")

```
