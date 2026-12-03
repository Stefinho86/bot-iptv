# handlers.py — cb_unban

```
@admin_router.callback_query(F.data.startswith("u:unban:"))
async def cb_unban(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    try:
        uid = int(pezzi[2])
    except (IndexError, ValueError):
        return await cb.answer("Pulsante non valido", show_alert=True)
    await cb.answer("Sbloccato")
    await db.unban(uid)
    await db.log(cb.from_user.id, "unban", str(uid))
    await cb.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(
        inline_keyboard=[[kb.open_row(uid)], kb.user_row(uid, False),
                          [InlineKeyboardButton(text="🏠 Menu",
                                                callback_data="a:menu")]]))

```
