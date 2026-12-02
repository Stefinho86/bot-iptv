# handlers.py — parte 10/10

```
    await _edit(cb.message, "Impostazioni", await _settings_kb())

@admin_router.callback_query(F.data == "s:proof")
async def s_proof(cb: CallbackQuery):
    await cb.answer("Foto di prova")
    cur = await db.get_int("send_proof")
    await db.set_setting("send_proof", "0" if cur else "1")
    await cb.message.edit_reply_markup(reply_markup=await _settings_kb())

@admin_router.callback_query(F.data == "s:gonly")
async def s_gonly(cb: CallbackQuery):
    await cb.answer("Filtro gruppo")
    cur = await db.get_int("group_only")
    await db.set_setting("group_only", "0" if cur else "1")
    await cb.message.edit_reply_markup(reply_markup=await _settings_kb())

@admin_router.callback_query(F.data == "s:toggle")
async def s_toggle(cb: CallbackQuery):
    cur = await db.get_int("enabled")
    await db.set_setting("enabled", "0" if cur else "1")
    await cb.answer("Bot spento" if cur else "Bot attivo")
    await cb.message.edit_reply_markup(reply_markup=await _settings_kb())

@admin_router.callback_query(F.data == "s:cool")
async def s_cool(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    attuale = await db.get_int("cooldown_days")
    await state.set_state(Ask.wait)
    await state.update_data(action="cooldown")
    await _edit(cb.message, f"L'attesa è impostata a <b>{attuale} giorni</b>.\n\n"
                            f"Da quanti giorni la vuoi?" + HINT, kb.nav("a:set"))

@admin_router.callback_query(F.data == "s:group")
async def s_group(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="setgroup")
    await _edit(cb.message, "Mandami l'ID del gruppo (inizia con -100). In alternativa scrivi "
                            "/setgroup dentro il gruppo." + HINT, kb.nav("a:set"))

@admin_router.callback_query(F.data == "s:link")
async def s_link(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="setlink")
    await _edit(cb.message, "Mandami il link d'invito del gruppo (https://t.me/+...)." + HINT,
                kb.nav("a:set"))

# ==================== ESPORTA ====================
@admin_router.message(Command("esporta"))
async def export_cmd(msg: Message, state: FSMContext):
    await state.clear()
    data = await db.all_free_payloads()
    if not data:
        return await msg.answer("Nessuna lista libera da esportare.",
                                reply_markup=await kb.admin_menu())
    path = Path("/tmp/export.json")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    await msg.answer_document(FSInputFile(path), reply_markup=await kb.admin_menu())

@admin_router.callback_query(F.data == "a:exp")
async def cb_exp(cb: CallbackQuery):
    data = await db.all_free_payloads()
    if not data:
        return await cb.answer("Nessuna lista libera", show_alert=True)
    await cb.answer()
    path = Path("/tmp/export.json")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    await cb.message.answer_document(FSInputFile(path))

# ==================== INSERIMENTO LIBERO ====================
@admin_router.message(StateFilter(None), F.chat.type == "private",
                      NotCommand(), F.text | F.photo)
async def freeform(msg: Message, state: FSMContext):
    text = msg.text or msg.caption or ""
    item = detect(text)
    if item:
        await _ask_confirm(msg, state, item)

# ==================== RISPOSTE AI PROMPT ====================
@admin_router.message(Ask.wait, F.text | F.photo)
async def ask_input(msg: Message, state: FSMContext):
    action = (await state.get_data()).get("action")
    raw = msg.text or msg.caption or ""

    if action == "cooldown":
        if not raw.strip().isdigit():
            return await msg.answer("Serve un numero. Riprova o scrivi /annulla.",
                                    reply_markup=kb.nav("a:set"))
        await db.set_setting("cooldown_days", raw.strip())
        await state.clear()
        return await msg.answer(f"Attesa impostata a {raw.strip()} giorni.",
                                reply_markup=await kb.admin_menu())

    if action == "setlink":
        if not raw.strip().startswith("http"):
            return await msg.answer("Serve un link che inizi con http. Riprova o scrivi /annulla.",
                                    reply_markup=kb.nav("a:set"))
        await db.set_setting("group_link", raw.strip())
        await state.clear()
        return await msg.answer("Link salvato.", reply_markup=await kb.admin_menu())

    if action == "setgroup":
        await db.set_setting("group_id", raw.strip())
        await state.clear()
        return await msg.answer(f"Gruppo impostato: <code>{raw.strip()}</code>",
                                reply_markup=await kb.admin_menu())

    if action == "utenti":
        await state.clear()
        return await _show_users(msg, raw.strip())

    if action == "revoca":
        if not raw.strip().isdigit():
            return await msg.answer("Serve il numero dell'assegnazione. Riprova o scrivi /annulla.",
                                    reply_markup=kb.nav("a:hist"))
        row = await db.revoke(int(raw.strip()))
        await state.clear()
        return await msg.answer("Assegnazione revocata." if row else "Assegnazione non trovata.",
                                reply_markup=await kb.admin_menu())

    if action == "admin_add":
        await state.clear()
        return await _add_by(msg, raw)

    if action == "admin_del":
        await state.clear()
        return await _del_by(msg, raw)

    uid = await _target(msg, raw)
    if not uid:
        return await _need_target(msg)
    await db.ensure_user(uid)

    if action == "ban":
        await db.ban(uid, "deciso da admin")
        await db.log(msg.from_user.id, "ban", str(uid))
        testo = f"Utente {uid} bannato."
    elif action == "unban":
        await db.unban(uid)
        testo = f"Utente {uid} sbloccato."
    elif action == "reset":
        await db.clear_next(uid)
        testo = f"Attesa azzerata per {uid}."
    else:
        await state.clear()
        return await msg.answer("Azione sconosciuta, riprova.",
                                reply_markup=await kb.admin_menu())

    await state.clear()
    await msg.answer(testo, reply_markup=await kb.admin_menu())

# ==================== PARACADUTE ====================
@admin_router.callback_query(F.data.startswith("a:"))
async def cb_fallback_a(cb: CallbackQuery):
    await cb.answer("Azione non disponibile, riapri il pannello con /admin")

@admin_router.callback_query(F.data.startswith("s:"))
async def cb_fallback_s(cb: CallbackQuery):
    await cb.answer("Azione non disponibile, riapri le impostazioni con /admin")

@admin_router.callback_query(F.data.startswith("o:"))
async def cb_fallback_o(cb: CallbackQuery):
    await cb.answer("Voce non disponibile, riapri con /orario")
```
