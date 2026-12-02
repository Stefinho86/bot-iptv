# handlers.py — parte 50/56

```
        if not uid:
            return await _need_target(msg)
        await db.unban(uid)
        return await msg.answer(f"Utente {uid} sbloccato.",
                                reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="unban")
    await msg.answer("Chi vuoi sbloccare? Mandami ID, @username o inoltra un suo messaggio."
                     + HINT, reply_markup=kb.nav("a:menu"))

@admin_router.message(Command("reset"))
async def reset_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        uid = await resolve_uid(msg.bot, p[1])
        if not uid:
            return await _need_target(msg)
        await db.clear_next(uid)
        return await msg.answer(f"Attesa azzerata per {uid}.",
                                reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="reset")
    await msg.answer("A chi vuoi azzerare l'attesa? Mandami ID, @username "
                     "o inoltra un suo messaggio." + HINT, reply_markup=kb.nav("a:menu"))

# ==================== AMMINISTRATORI ====================
async def _add_by(msg, raw):
    uid = await resolve_uid(msg.bot, raw)
    nome = raw.strip().lstrip("@").strip()
    if uid:
        await db.add_admin(uid, nome or None, msg.from_user.id)
        await db.log(msg.from_user.id, "admin_add", str(uid))
        return await msg.answer(f"{uid} ora è amministratore.",
                                reply_markup=await kb.admin_menu())
    if not nome or " " in nome:
        return await _need_target(msg)
    await db.add_admin_name(nome, msg.from_user.id)
    await db.log(msg.from_user.id, "admin_add_name", nome)
    await msg.answer(f"@{nome} ora è amministratore, senza bisogno di ID.\n\n"
                     f"Funziona appena scrive al bot o nel gruppo. "
                     f"Se cambia username va riaggiunto.",
                     reply_markup=await kb.admin_menu())

async def _del_by(msg, raw):
    uid = await resolve_uid(msg.bot, raw)
    nome = raw.strip().lstrip("@").strip()
    fatto = False
    if uid:
        await db.del_admin(uid)
        await db.clear_anon_by_user(uid)
        fatto = True
    if nome and " " not in nome:
        await db.del_admin_name(nome)
        fatto = True
    if not fatto:
        return await _need_target(msg)
    await db.log(msg.from_user.id, "admin_del", str(uid or nome))
    await msg.answer(f"{uid or '@' + nome} non è più amministratore.",
                     reply_markup=await kb.admin_menu())
```
