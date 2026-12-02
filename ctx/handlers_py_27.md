# handlers.py — parte 27/56

```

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

```
