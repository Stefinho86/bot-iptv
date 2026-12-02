# handlers.py — parte 52/56

```
@admin_router.callback_query(F.data.startswith("a:rmadmin:"))
async def cb_rmadmin(cb: CallbackQuery):
    uid = int(cb.data.split(":")[2])
    await cb.answer("Rimosso")
    await db.del_admin(uid)
    await db.clear_anon_by_user(uid)
    await db.log(cb.from_user.id, "admin_del", str(uid))
    await _show_admins(cb)

@admin_router.callback_query(F.data.startswith("a:rmname:"))
async def cb_rmname(cb: CallbackQuery):
    nome = cb.data.split(":", 2)[2]
    await cb.answer("Rimosso")
    await db.del_admin_name(nome)
    await db.log(cb.from_user.id, "admin_del_name", nome)
    await _show_admins(cb)


# ==================== IMPOSTAZIONI ====================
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

@admin_router.message(Command("setgroup"))
async def setgroup_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        gid = p[1].strip()
        await db.set_setting("group_id", gid)
        return await msg.answer(f"Gruppo impostato: <code>{gid}</code>",
                                reply_markup=await kb.admin_menu())
    if msg.chat.type != "private":
        await db.set_setting("group_id", str(msg.chat.id))
        return await msg.answer(f"Gruppo impostato: <code>{msg.chat.id}</code>\n"
                                f"Ora solo i membri possono usare il bot.",
                                reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="setgroup")
    await msg.answer("Mandami l'ID del gruppo (inizia con -100). In alternativa scrivi "
                     "/setgroup dentro il gruppo." + HINT, reply_markup=kb.nav("a:set"))

@admin_router.message(Command("setlink"))
async def setlink_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
```
