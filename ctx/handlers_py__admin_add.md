# handlers.py — admin_add

```
@admin_router.message(Command("admin_add"))
async def admin_add(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        return await _add_by(msg, p[1])
    await state.set_state(Ask.wait)
    await state.update_data(action="admin_add")
    await msg.answer("Chi vuoi aggiungere come amministratore?\n\n"
                     "Mandami lo @username: funziona anche se non ha mai scritto al bot.\n"
                     "In alternativa l'ID numerico o un messaggio inoltrato." + HINT,
                     reply_markup=kb.nav("a:menu"))

```
