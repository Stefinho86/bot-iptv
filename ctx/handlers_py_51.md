# handlers.py — parte 51/56

```
        fatto = True
    if not fatto:
        return await _need_target(msg)
    await db.log(msg.from_user.id, "admin_del", str(uid or nome))
    await msg.answer(f"{uid or '@' + nome} non è più amministratore.",
                     reply_markup=await kb.admin_menu())

@admin_router.message(Command("admin_add"))
async def admin_add(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        return await _add_by(msg, p[1])
    await state.set_state(Ask.wait)
    await state.update_data(action="admin_add")
    await msg.answer("Chi vuoi aggiungere come amministratore?\n\n"
                     "Mandami lo @username: funziona anche se non ha mai scritto al bot.\n"
                     "In alternativa l'ID numerico o un messaggio inoltrato." + HINT,
                     reply_markup=kb.nav("a:menu"))

@admin_router.message(Command("admin_del"))
async def admin_del(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        return await _del_by(msg, p[1])
    await state.set_state(Ask.wait)
    await state.update_data(action="admin_del")
    await msg.answer("Chi vuoi rimuovere dagli amministratori? Mandami ID, @username "
                     "o inoltra un suo messaggio." + HINT, reply_markup=kb.nav("a:menu"))

async def _show_admins(cb):
    righe = await db.all_admins()
    nomi = await db.list_admin_names()
    proprietari = sorted(config.SUPER_ADMINS)
    altri = [r for r in righe if r["user_id"] not in config.SUPER_ADMINS]
    tastiera = []
    for uid in proprietari:
        tastiera.append([
            InlineKeyboardButton(text=f"👑 {uid}", url=f"tg://user?id={uid}"),
            InlineKeyboardButton(text="proprietario", callback_data="a:noop"),
        ])
    for r in altri:
        nome = (_pulisci_user(r["username"]) or "no username")[:9]
        tastiera.append([
            InlineKeyboardButton(text=f"🛡 {nome} · {r['user_id']}",
                                 url=_link(r["user_id"], r["username"])),
            InlineKeyboardButton(text="Rimuovi",
                                 callback_data=f"a:rmadmin:{r['user_id']}"),
        ])
    for r in nomi:
        nome = _pulisci_user(r["username"])[:18]
        tastiera.append([
            InlineKeyboardButton(text=f"🛡 @{nome}", url=f"https://t.me/{nome}"),
            InlineKeyboardButton(text="Rimuovi",
                                 callback_data=f"a:rmname:{nome}"),
        ])
    tastiera.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")])
    tastiera.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    await _mostra(cb, f"👑 Proprietario: {len(proprietari)} · "
```
