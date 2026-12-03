# handlers.py — cb_ban

```
@admin_router.callback_query(F.data.startswith("u:ban:"))
async def cb_ban(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    try:
        uid = int(pezzi[2])
    except (IndexError, ValueError):
        return await cb.answer("Pulsante non valido", show_alert=True)
    await cb.answer("Bannato")
    await db.ensure_user(uid)
    await db.ban(uid, "deciso da admin")
    await db.log(cb.from_user.id, "ban", str(uid))
    await cb.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(
        inline_keyboard=[[kb.open_row(uid)], kb.user_row(uid, True),
                          [InlineKeyboardButton(text="🏠 Menu",
                                                callback_data="a:menu")]]))


```
