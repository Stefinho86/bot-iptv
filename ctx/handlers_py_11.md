# handlers.py — parte 11/23

```
@admin_router.callback_query(F.data == "a:users")
async def cb_users(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="utenti")
    await _edit(cb.message, "Chi vuoi cercare? Mandami ID o @username." + HINT,
                kb.nav("a:menu"))

@admin_router.callback_query(F.data == "a:revoca")
async def cb_revoca(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="revoca")
    await _edit(cb.message, "Quale assegnazione vuoi revocare? Mandami il numero "
                            "(lo trovi in Assegnazioni)." + HINT, kb.nav("a:hist"))

@admin_router.callback_query(F.data == "a:reset")
async def cb_reset(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="reset")
    await _edit(cb.message, "A chi vuoi azzerare l'attesa? Mandami ID, @username "
                            "o inoltra un suo messaggio." + HINT, kb.nav("a:menu"))

@admin_router.callback_query(F.data == "a:admin_add")
async def cb_admin_add(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="admin_add")
    await _edit(cb.message, "Chi vuoi aggiungere come amministratore?\n\n"
                            "Mandami lo @username: funziona anche se non ha mai scritto al bot.\n"
                            "In alternativa l'ID numerico o un messaggio inoltrato." + HINT,
                kb.nav("a:menu"))

@admin_router.callback_query(F.data == "a:admin_del")
async def cb_admin_del(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="admin_del")
    await _edit(cb.message, "Chi vuoi rimuovere dagli amministratori? Mandami ID, @username "
                            "o inoltra un suo messaggio." + HINT, kb.nav("a:menu"))

@admin_router.callback_query(F.data == "a:toggle")
async def cb_toggle(cb: CallbackQuery):
    cur = await db.get_int("enabled")
    await db.set_setting("enabled", "0" if cur else "1")
    await cb.answer("Bot spento" if cur else "Bot attivo")
    await _edit(cb.message, await _quadro(await db.stats()), await kb.admin_menu())

# ==================== FASCIA SILENZIO ====================
async def _fascia_kbd():
    """Tastiera della fascia: quella di orario, più il pulsante del silenzio totale."""
    acceso, da, a = await orario.impostazioni()
    kbd = orario.kb(acceso, da, a)
    if inspect.isawaitable(kbd):
        kbd = await kbd
    totale = await db.get_int("sil_totale") == 1
    bottone = [InlineKeyboardButton(
        text=("🔕 Silenzio totale: ON — tocca per togliere"
              if totale else "🔔 Silenzio totale: OFF — tocca per attivare"),
        callback_data="o:totale")]
    righe = list(kbd.inline_keyboard)
    posizione = max(0, len(righe) - 2)
    righe.insert(posizione, bottone)
    return InlineKeyboardMarkup(inline_keyboard=righe)

async def _fascia_testo():
    base = orario.testo()
    if inspect.isawaitable(base):
        base = await base
    totale = await db.get_int("sil_totale") == 1
    stato = "ON — solo gli admin passano, liste e risposte sospese" if totale else "OFF"
    return base + f"\n\n🔕 <b>Silenzio totale: {stato}</b>"

async def _mostra_fascia(target, edit):
    testo = await _fascia_testo()
    kbd = await _fascia_kbd()
    if edit:
        await _edit(target, testo, kbd)
    else:
        await target.answer(testo, reply_markup=kbd)

@admin_router.message(Command("orario"))
async def orario_cmd(msg: Message, state: FSMContext):
    await state.clear()
    await _mostra_fascia(msg, edit=False)

@admin_router.callback_query(F.data == "a:orario")
async def cb_orario(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await _mostra_fascia(cb.message, edit=True)

@admin_router.callback_query(F.data == "o:toggle")
async def cb_orario_toggle(cb: CallbackQuery):
    cur = await db.get_int("silenzio_on")
    await db.set_setting("silenzio_on", "0" if cur else "1")
    await db.log(cb.from_user.id, "silenzio", "spenta" if cur else "attivata")
    await cb.answer("Fascia spenta" if cur else "Fascia attivata")
    await _mostra_fascia(cb.message, edit=True)

@admin_router.callback_query(F.data == "o:totale")
async def cb_orario_totale(cb: CallbackQuery):
    cur = await db.get_int("sil_totale")
    await db.set_setting("sil_totale", "0" if cur else "1")
    await db.log(cb.from_user.id, "silenzio",
                 "totale spento" if cur else "totale attivato")
    await cb.answer("Silenzio totale spento" if cur else "Silenzio totale attivato")
    await _mostra_fascia(cb.message, edit=True)

@admin_router.message(Command("silenzio"))
async def silenzio_cmd(msg: Message, state: FSMContext):
    await state.clear()
    cur = await db.get_int("sil_totale")
    await db.set_setting("sil_totale", "0" if cur else "1")
    await db.log(msg.from_user.id, "silenzio",
                 "totale spento" if cur else "totale attivato")
    await msg.answer("🔔 Silenzio totale tolto: il bot risponde di nuovo a tutti."
                     if cur else
                     "🔕 Silenzio totale attivo: solo gli admin passano, "
                     "nessuna lista e nessuna risposta agli utenti.",
                     reply_markup=await kb.admin_menu())

@admin_router.callback_query(F.data == "o:da")
async def cb_orario_da(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    _acceso, da, _a = await orario.impostazioni()
    await state.set_state(SetTxt.sil_da)
    await _edit(cb.message, f"Inizio della fascia. Attuale: <b>{da}</b>\n\n"
                            f"Mandami l'ora nel formato <code>00:00</code> (ora di Roma)." + HINT,
                kb.nav("a:orario"))

@admin_router.callback_query(F.data == "o:a")
async def cb_orario_a(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    _acceso, _da, a = await orario.impostazioni()
    await state.set_state(SetTxt.sil_a)
    await _edit(cb.message, f"Fine della fascia. Attuale: <b>{a}</b>\n\n"
                            f"Mandami l'ora nel formato <code>07:00</code> (ora di Roma)." + HINT,
                kb.nav("a:orario"))

@admin_router.callback_query(F.data.startswith("o:f:"))
async def cb_orario_flag(cb: CallbackQuery):
    chiave = (cb.data or "").split(":", 2)[2]
    if chiave not in orario.CHIAVI:
        return await cb.answer("Voce sconosciuta", show_alert=True)
    cur = await db.get_int(chiave)
    await db.set_setting(chiave, "0" if cur else "1")
    await db.log(cb.from_user.id, "silenzio",
                 f"{chiave} {'spento' if cur else 'acceso'}")
```
