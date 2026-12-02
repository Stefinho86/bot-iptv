# handlers.py — parte 21/23

```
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
                      f"🛡 Admin: {len(altri) + len(nomi)}",
                  InlineKeyboardMarkup(inline_keyboard=tastiera))

@admin_router.callback_query(F.data == "a:alladmins")
async def cb_alladmins(cb: CallbackQuery):
    await cb.answer()
    await _show_admins(cb)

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
    if len(p) > 1:
        await db.set_setting("group_link", p[1].strip())
        return await msg.answer("Link salvato.", reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="setlink")
    await msg.answer("Mandami il link d'invito del gruppo (https://t.me/+...)." + HINT,
                     reply_markup=kb.nav("a:set"))

@admin_router.message(Command("toggle"))
async def toggle_cmd(msg: Message, state: FSMContext):
    await state.clear()
    cur = await db.get_int("enabled")
    await db.set_setting("enabled", "0" if cur else "1")
    await msg.answer("Bot spento. Nessuno riceverà liste." if cur else "Bot attivo.",
                     reply_markup=await kb.admin_menu())

async def _settings_kb():
    acceso, da, a = await orario.impostazioni()
    fascia = orario.stato_breve(acceso, da, a)
    if await _silenzio_totale():
        fascia = "🔕 silenzio totale"
    return kb.settings_kb(await db.get_int("cooldown_days"),
                          await db.get_int("send_proof"),
                          await db.get_int("enabled"),
                          await db.get_int("group_only"),
                          await db.get_setting("group_id"),
                          fascia)

@admin_router.callback_query(F.data == "a:set")
async def cb_set(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
```
