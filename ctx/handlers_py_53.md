# handlers.py — parte 53/58

```
    await msg.answer("Chi vuoi rimuovere dagli amministratori? Mandami ID, @username "
                     "o inoltra un suo messaggio." + HINT, reply_markup=kb.nav("a:menu"))

async def _show_admins(cb):
    righe = await db.all_admins()
    nomi = await db.list_admin_names()
    proprietari = sorted(config.SUPER_ADMINS)
    altri = [r for r in righe if r["user_id"] not in config.SUPER_ADMINS]
    corpo, azioni = [], []
    for uid in proprietari:
        corpo.append(["👑", str(uid), "proprietario", "—"])
        azioni.append(InlineKeyboardButton(text=f"👑 {uid}",
                                           url=f"tg://user?id={uid}"))
    for r in altri:
        nome = _pulisci_user(r["username"]) or "no username"
        corpo.append(["🛡", str(r["user_id"]), nome, "admin"])
        azioni.append(InlineKeyboardButton(
            text=f"🗑 {nome[:10]}", callback_data=f"a:rmadmin:{r['user_id']}"))
    for r in nomi:
        nome = _pulisci_user(r["username"])
        corpo.append(["🛡", "—", f"@{nome}", "solo nome"])
        azioni.append(InlineKeyboardButton(
            text=f"🗑 @{nome[:10]}", callback_data=f"a:rmname:{nome}"))
    tab = _tabella(["", "ID", "NOME", "TIPO"], corpo, larghezze=[2, 13, 18, 11])
    righe_kbd = [azioni[i:i + 4] for i in range(0, len(azioni), 4)]
    righe_kbd.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")])
    righe_kbd.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    testa = (f"<b>🛡 Amministratori</b>\n"
             f"👑 Proprietario: {len(proprietari)} · 🛡 Admin: {len(altri) + len(nomi)}\n"
             f"Il cestino rimuove. Chi è «solo nome» non ha ancora scritto al bot.")
    await _mostra(cb, f"{testa}\n\n{tab}",
                  InlineKeyboardMarkup(inline_keyboard=righe_kbd))

@admin_router.callback_query(F.data == "a:alladmins")
async def cb_alladmins(cb: CallbackQuery):
    await cb.answer()
    await _show_admins(cb)

@admin_router.callback_query(F.data.startswith("a:rmadmin:"))
async def cb_rmadmin(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    try:
        uid = int(pezzi[2])
    except (IndexError, ValueError):
        return await cb.answer("Pulsante non valido", show_alert=True)
    await cb.answer("Rimosso")
    await db.del_admin(uid)
    await db.clear_anon_by_user(uid)
    await db.log(cb.from_user.id, "admin_del", str(uid))
    await _show_admins(cb)


@admin_router.callback_query(F.data.startswith("a:rmname:"))
async def cb_rmname(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":", 2)
    if len(pezzi) < 3 or not pezzi[2]:
        return await cb.answer("Pulsante non valido", show_alert=True)
    nome = pezzi[2]
    await cb.answer("Rimosso")
    await db.del_admin_name(nome)
```
