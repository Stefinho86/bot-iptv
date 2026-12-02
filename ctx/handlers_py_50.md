# handlers.py — parte 50/58

```
        return await msg.answer("Revocata." if row else "ID assegnazione non valido.",
                                reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="revoca")
    await msg.answer("Quale assegnazione vuoi revocare? Mandami il numero "
                     "(lo trovi con /assegnazioni)." + HINT,
                     reply_markup=kb.nav("a:hist:all:0"))

# ==================== UTENTI ====================
@admin_router.message(Command("utenti"))
async def users_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        return await _show_users(msg, p[1])
    await state.set_state(Ask.wait)
    await state.update_data(action="utenti")
    await msg.answer("Chi vuoi cercare? Mandami ID o @username." + HINT,
                     reply_markup=kb.nav("a:menu"))

async def _show_users(msg, q):
    rows = await db.find_users(q)
    if not rows:
        return await msg.answer("Nessun utente trovato.",
                                reply_markup=kb.nav("a:menu"))
    corpo, azioni = [], []
    for n, r in enumerate(rows, 1):
        bannato = bool(r["banned"])
        corpo.append([str(n), _nome(r), _utente(r), str(r["user_id"]),
                      "sì" if bannato else "no",
                      _ora(r["next_available"]) if r["next_available"] else "—"])
        azioni.append(InlineKeyboardButton(
            text=f"{n}. {'♻️' if bannato else '🚫'}",
            callback_data=f"u:{'unban' if bannato else 'ban'}:{r['user_id']}"))
    tab = _tabella(["#", "NOME", "USERNAME", "ID", "BAN", "PROSSIMA"], corpo,
                   larghezze=[2, 16, 14, 12, 4, 12])
    righe_kbd = [azioni[i:i + 5] for i in range(0, len(azioni), 5)]
    righe_kbd.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")])
    righe_kbd.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    await msg.answer(f"<b>👤 Trovati: {len(rows)}</b>\n\n{tab}",
                     reply_markup=InlineKeyboardMarkup(inline_keyboard=righe_kbd))
  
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


@admin_router.callback_query(F.data.startswith("u:unban:"))
```
