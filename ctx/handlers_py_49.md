# handlers.py — parte 49/56

```
        return await msg.answer("Nessun utente trovato.",
                                reply_markup=kb.nav("a:menu"))
    for r in rows:
        await msg.answer(
            f"<b>{_esc(_nome(r))}</b> · {_esc(_utente(r))} · <code>{r['user_id']}</code>\n"
            f"bannato: {'si' if r['banned'] else 'no'} · prossima: "
            f"{_ora(r['next_available']) if r['next_available'] else '-'}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [kb.open_row(r["user_id"], r["username"])],
                kb.user_row(r["user_id"], bool(r["banned"])),
                [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")],
                [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
            ]))

@admin_router.callback_query(F.data.startswith("u:ban:"))
async def cb_ban(cb: CallbackQuery):
    uid = int(cb.data.split(":")[2])
    await cb.answer("Bannato")
    await db.ensure_user(uid)
    await db.ban(uid, "deciso da admin")
    await db.log(cb.from_user.id, "ban", str(uid))
    await cb.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(
        inline_keyboard=[[kb.open_row(uid)], kb.user_row(uid, True),
                          [InlineKeyboardButton(text="🏠 Menu",
                                                callback_data="a:menu")]]))

@admin_router.callback_query(F.data.startswith("u:unban:"))
async def cb_unban(cb: CallbackQuery):
    uid = int(cb.data.split(":")[2])
    await cb.answer("Sbloccato")
    await db.unban(uid)
    await cb.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(
        inline_keyboard=[[kb.open_row(uid)], kb.user_row(uid, False),
                          [InlineKeyboardButton(text="🏠 Menu",
                                                callback_data="a:menu")]]))

@admin_router.message(Command("ban"))
async def ban_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=2)
    if len(p) > 1:
        uid = await resolve_uid(msg.bot, p[1])
        if not uid:
            return await _need_target(msg)
        await db.ensure_user(uid)
        await db.ban(uid, p[2] if len(p) > 2 else "deciso da admin")
        await db.log(msg.from_user.id, "ban", str(uid))
        return await msg.answer(f"Utente {uid} bannato.",
                                reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="ban")
    await msg.answer("Chi vuoi bannare? Mandami ID, @username o inoltra un suo messaggio."
                     + HINT, reply_markup=kb.nav("a:menu"))

@admin_router.message(Command("unban"))
async def unban_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        uid = await resolve_uid(msg.bot, p[1])
```
