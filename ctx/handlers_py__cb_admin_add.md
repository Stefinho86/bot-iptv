# handlers.py — cb_admin_add

```
@admin_router.callback_query(F.data == "a:admin_add")
async def cb_admin_add(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="admin_add")
    await _edit(cb.message, "Chi vuoi aggiungere come amministratore?\n\n"
                            "Mandami lo @username: funziona anche se non ha mai scritto al bot.\n"
                            "In alternativa l'ID numerico o un messaggio inoltrato." + HINT,
                kb.nav("a:menu"))

```
