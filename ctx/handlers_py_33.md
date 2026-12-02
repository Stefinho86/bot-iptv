# handlers.py — parte 33/56

```
@admin_router.message(SetTxt.punizione)
async def set_punizione(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:pun"))
    if len(t) > 80:
        return await msg.answer("Tienilo sotto gli 80 caratteri: va dentro due frasi.",
                                reply_markup=kb.nav("a:pun"))
    await db.set_setting("punizione", t)
    await state.clear()
    await msg.answer(f"Punizione impostata: <b>{_esc(t)}</b>",
                     reply_markup=await _pun_kb())

@admin_router.message(SetTxt.pun_gruppo)
async def set_pun_gruppo(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:pun"))
    await db.set_setting("pun_gruppo", msg.html_text)
    await state.clear()
    await msg.answer("Messaggio per il gruppo aggiornato.", reply_markup=await _pun_kb())

@admin_router.message(SetTxt.pun_admin)
async def set_pun_admin(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:pun"))
    await db.set_setting("pun_admin", msg.html_text)
    await state.clear()
    await msg.answer("Messaggio per gli admin aggiornato.", reply_markup=await _pun_kb())

# ==================== BARZELLETTE (impostazioni) ====================
async def _joke_text():
    acceso = await db.get_int("joke_on")
    api = _esc(await db.get_setting("joke_api"))
    testo = _esc(await db.get_setting("joke_testo"))
    return ("<b>🤡 Barzellette sul tag</b>\n\n"
            "Quando il bot viene taggato nel gruppo per <b>chiedere una lista</b> risponde "
            "con una battuta e poi con la frase finale.\n"
            "Quando invece lo si tagga per ringraziare non parte nessuna barzelletta: "
            "lo decide il classificatore.\n\n"
            f"Stato: <b>{'ATTIVE' if acceso else 'SPENTE'}</b>\n"
            f"Riserva interna: <b>{len(BARZELLETTE)}</b> battute in italiano\n\n"
            f"<b>Frase finale</b>\n{testo}\n\n"
            f"<b>Servizio esterno</b>\n{api or 'nessuno (solo riserva interna)'}\n\n"
            "Servizio predefinito: archivio Battute.json su GitHub, in italiano. "
            "Se non risponde, il bot usa la riserva interna.")

async def _joke_kb():
    acceso = await db.get_int("joke_on")
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=("⛔ Spegni barzellette" if acceso else "✅ Accendi barzellette"),
                              callback_data="j:toggle")],
        [InlineKeyboardButton(text="✏️ Frase finale", callback_data="j:testo")],
        [InlineKeyboardButton(text="🌐 Servizio esterno", callback_data="j:api")],
        [InlineKeyboardButton(text="🎲 Prova ora", callback_data="j:prova")],
        [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:set")],
        [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
    ])

```
