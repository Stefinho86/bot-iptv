# handlers.py — cb_comandi

```
@admin_router.callback_query(F.data == "a:comandi")
async def cb_comandi(cb: CallbackQuery):
    await cb.answer()
    await _edit(cb.message, _comandi_text(), kb.nav("a:menu"))

```
