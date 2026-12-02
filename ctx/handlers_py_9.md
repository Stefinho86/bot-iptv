# handlers.py — parte 9/10

```
        who = f"@{r['username']}" if r["username"] else (
            _nome(r) if r["full_name"] else str(r["user_id"]))
        if len(who) > 20:
            who = who[:19] + "…"
        when = _ora(r["assigned_at"], "%d/%m %H:%M")
        blocchi.append(f"<b>#{r['id']}</b> · {when}\n"
                       f"L#{r['list_id']} · <i>{_esc(r['kind'] or '?')}</i> · {_esc(who)}\n"
                       f"→ {_stato_thanks(r)}")
    bottoni = []
    for r in fetta:
        if r["revoked"]:
            continue
        bottoni.append([InlineKeyboardButton(text=f"↩️ Revoca #{r['id']}",
                                             callback_data=f"a:rev:{r['id']}:{page}")])
    nav = [
        InlineKeyboardButton(text="◀️" if page > 0 else "·",
                             callback_data=f"a:hist:{max(0, page - 1)}"),
        InlineKeyboardButton(text=f"pag. {page + 1}/{pagine}", callback_data="a:noop"),
        InlineKeyboardButton(text="▶️" if page + 1 < pagine else "·",
                             callback_data=f"a:hist:{min(pagine - 1, page + 1)}"),
    ]
    bottoni.append(nav)
    bottoni.append([InlineKeyboardButton(text="🖐 Ringraziamenti",
                                         callback_data="a:man")])
    bottoni.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")])
    bottoni.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    testo = (f"<b>📤 Assegnazioni</b> · {tot} totali · pagina {page + 1}/{pagine}\n"
             f"✅ {st['si']} · ⏳ {st['attesa']} · ❌ {st['no']} · 🚫 {st['rev']}\n"
             f"──────────\n\n" + "\n\n".join(blocchi))
    kbd = InlineKeyboardMarkup(inline_keyboard=bottoni)
    if edit:
        return await _edit(target, testo, kbd)
    await target.answer(testo, reply_markup=kbd)

@admin_router.callback_query(F.data.startswith("a:rev:"))
async def revoke_cb(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    try:
        aid = int(pezzi[2])
        page = int(pezzi[3])
    except (IndexError, ValueError):
        aid, page = int(pezzi[2]), 0
    row = await db.revoke(aid)
    await cb.answer("Revocata" if row else "Non trovata")
    if row:
        await db.log(cb.from_user.id, "revoca", str(row["id"]))
    await _hist(cb.message, edit=True, page=page)

@admin_router.message(Command("revoca"))
async def revoca_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        row = await db.revoke(int(p[1])) if p[1].isdigit() else None
        return await msg.answer("Revocata." if row else "ID assegnazione non valido.",
                                reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="revoca")
    await msg.answer("Quale assegnazione vuoi revocare? Mandami il numero "
                     "(lo trovi con /assegnazioni)." + HINT, reply_markup=kb.nav("a:hist"))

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
