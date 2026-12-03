# handlers.py — s_link

```
@admin_router.callback_query(F.data == "s:link")
async def s_link(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="setlink")
    await _edit(cb.message, "Mandami il link d'invito del gruppo (https://t.me/+...)." + HINT,
                kb.nav("a:set"))

# ==================== ESPORTA ====================
```
