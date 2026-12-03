# handlers.py — s_group

```
@admin_router.callback_query(F.data == "s:group")
async def s_group(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="setgroup")
    await _edit(cb.message, "Mandami l'ID del gruppo (inizia con -100). In alternativa scrivi "
                            "/setgroup dentro il gruppo." + HINT, kb.nav("a:set"))

```
