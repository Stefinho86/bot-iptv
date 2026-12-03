# handlers.py — cooldown_cmd

```
@admin_router.message(Command("cooldown"))
async def cooldown_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        if not p[1].isdigit():
            return await msg.answer("Serve un numero di giorni, per esempio /cooldown 7",
                                    reply_markup=kb.nav("a:set"))
        await db.set_setting("cooldown_days", p[1])
        return await msg.answer(f"Attesa impostata a {p[1]} giorni.",
                                reply_markup=await kb.admin_menu())
    attuale = await db.get_int("cooldown_days")
    await state.set_state(Ask.wait)
    await state.update_data(action="cooldown")
    await msg.answer(f"L'attesa è impostata a <b>{attuale} giorni</b>.\n\n"
                     f"Da quanti giorni la vuoi? Mandami un numero." + HINT,
                     reply_markup=kb.nav("a:set"))

```
