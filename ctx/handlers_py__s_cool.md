# handlers.py — s_cool

```
@admin_router.callback_query(F.data == "s:cool")
async def s_cool(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    attuale = await db.get_int("cooldown_days")
    await state.set_state(Ask.wait)
    await state.update_data(action="cooldown")
    await _edit(cb.message, f"L'attesa è impostata a <b>{attuale} giorni</b>.\n\n"
                            f"Da quanti giorni la vuoi?" + HINT, kb.nav("a:set"))

```
