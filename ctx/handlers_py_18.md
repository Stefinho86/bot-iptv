# handlers.py — parte 18/58

```
                callback_data=f"a:manl:{r['id']}:{uid}")])
        bottoni.append([InlineKeyboardButton(text="⬅️ Indietro",
                                             callback_data=f"a:man:{page}:{page}")])
        bottoni.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
        chi = _nome(utente) if utente else str(uid)
        await cb.answer()
        await _edit(cb.message,
                    f"<b>🖐 {_esc(chi)}</b> · ID <code>{uid}</code>\n\n"
                    f"Liste prese: <b>{len(righe)}</b>. Scegline una per cambiarne lo stato.",
                    InlineKeyboardMarkup(inline_keyboard=bottoni))
    except Exception as e:
        await _avvisa(cb, e)

@admin_router.callback_query(F.data.startswith("a:manl:"))
async def cb_man_lista(cb: CallbackQuery):
    try:
        _, _, aid, uid = cb.data.split(":")
        aid, uid = int(aid), int(uid)
        r = await db.get_assignment(aid)
        if not r:
            return await cb.answer("Assegnazione non trovata", show_alert=True)
        bottoni = [
            [InlineKeyboardButton(text="✅ SEGNA RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:1:{uid}")],
            [InlineKeyboardButton(text="❌ SEGNA NON RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:0:{uid}")],
            [InlineKeyboardButton(text="⬅️ Indietro", callback_data=f"a:manu:{uid}:0")],
            [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
        ]
        await cb.answer()
        await _edit(cb.message,
                    f"<b>Assegnazione #{aid}</b>\n\n"
                    f"Lista: L#{r['list_id']}\n"
                    f"Data: {_ora(r['assigned_at'])}\n"
                    f"Stato attuale: {_stato_thanks(r)}\n\n"
                    f"Scegli il nuovo stato.",
                    InlineKeyboardMarkup(inline_keyboard=bottoni))
    except Exception as e:
        await _avvisa(cb, e)

@admin_router.callback_query(F.data.startswith("a:manset:"))
async def cb_man_set(cb: CallbackQuery):
    try:
        _, _, aid, si, uid = cb.data.split(":")
        aid, uid, si = int(aid), int(uid), si == "1"
        await db.set_thanked(aid, si)
        await db.log(cb.from_user.id, "thanks_man",
                     f"assegnazione {aid} -> {'si' if si else 'no'}")
        r = await db.get_assignment(aid)
        bottoni = [
            [InlineKeyboardButton(text="✅ SEGNA RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:1:{uid}")],
            [InlineKeyboardButton(text="❌ SEGNA NON RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:0:{uid}")],
            [InlineKeyboardButton(text="⬅️ Indietro", callback_data=f"a:manu:{uid}:0")],
            [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
        ]
        await cb.answer("Ringraziato" if si else "Non ringraziato")
        await _edit(cb.message,
                    f"<b>Assegnazione #{aid}</b>\n\n"
```
