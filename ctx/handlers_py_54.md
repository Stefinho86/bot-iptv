# handlers.py — parte 54/56

```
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
```
