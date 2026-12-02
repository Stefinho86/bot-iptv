# handlers.py — parte 53/56

```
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
```
