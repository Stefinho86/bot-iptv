# handlers.py — parte 13/23

```
                     reply_markup=await _frasi_kb())

# ==================== PUNIZIONE MANCATO RINGRAZIAMENTO ====================
PUN_HINT = ("\n\nSegnaposto: <code>{user}</code> menzione dell'utente, <code>{name}</code> "
            "nome, <code>{id}</code> ID, <code>{minuti}</code> minuti, "
            "<code>{punizione}</code> punizione, <code>{lista}</code> numero lista, "
            "<code>{quando}</code> data e ora.")

async def _pun_text():
    punizione = _esc(await db.get_setting("punizione"))
    gruppo = await db.get_setting("pun_gruppo")
    admin = await db.get_setting("pun_admin")
    destinatari = set(config.SUPER_ADMINS)
    for r in await db.all_admins():
        destinatari.add(r["user_id"])
    return ("<b>⚖️ Punizione per mancato ringraziamento</b>\n\n"
            "Allo scadere dei minuti il bot non lancia comandi a bot esterni: avvisa nel "
            "gruppo l'utente e manda un privato a tutti gli admin e superadmin, che "
            "applicano la punizione a mano.\n\n"
            f"<b>Punizione impostata</b>\n{punizione}\n\n"
            f"<b>Messaggio nel gruppo</b>\n{gruppo}\n\n"
            f"<b>Messaggio agli admin</b>\n{admin}\n\n"
            f"Destinatari del privato: <b>{len(destinatari)}</b> admin e superadmin.")

async def _pun_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Cambia punizione", callback_data="pun:azione")],
        [InlineKeyboardButton(text="✏️ Messaggio nel gruppo", callback_data="pun:gruppo")],
        [InlineKeyboardButton(text="✏️ Messaggio agli admin", callback_data="pun:admin")],
        [InlineKeyboardButton(text="🧪 Prova messaggio admin", callback_data="pun:prova")],
        [InlineKeyboardButton(text="♻️ Ripristina predefiniti", callback_data="pun:reset")],
        [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:set")],
        [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
    ])

@admin_router.callback_query(F.data == "a:pun")
async def cb_pun(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, await _pun_text(), await _pun_kb())

@admin_router.callback_query(F.data.startswith("pun:"))
async def cb_pun_act(cb: CallbackQuery, state: FSMContext):
    cosa = cb.data.split(":")[1]
    if cosa == "azione":
        await cb.answer()
        attuale = _esc(await db.get_setting("punizione"))
        await state.set_state(SetTxt.punizione)
        return await _edit(cb.message, "Che punizione si applica a chi non ringrazia?\n\n"
                                       f"Attuale: <b>{attuale}</b>\n\n"
                                       "Testo libero e breve: ammonizione, muto 24 ore, ban, "
                                       "richiamo ufficiale... entra in entrambi i messaggi." + HINT,
                          kb.nav("a:pun"))
    if cosa == "gruppo":
        await cb.answer()
        await state.set_state(SetTxt.pun_gruppo)
        return await _edit(cb.message,
                           "Messaggio mandato <b>nel gruppo</b>, taggando l'utente."
                           + PUN_HINT + HINT, kb.nav("a:pun"))
    if cosa == "admin":
        await cb.answer()
        await state.set_state(SetTxt.pun_admin)
        return await _edit(cb.message,
                           "Messaggio mandato <b>in privato agli admin</b>."
                           + PUN_HINT + HINT, kb.nav("a:pun"))
    if cosa == "prova":
        minuti = await db.get_int("thanks_min")
        valori = {"user": "@prova", "name": "Mario Rossi", "id": 123456789,
                  "minuti": minuti,
                  "punizione": _esc(await db.get_setting("punizione")),
                  "lista": 42,
                  "quando": _ora(dt.datetime.now(dt.timezone.utc))}
        testo = _fmt(await db.get_setting("pun_admin"), **valori)
        if cb.from_user.id == kb.ANON_ID:
            destinatario = cb.message.chat.id
        else:
            destinatario = cb.from_user.id
        try:
            await cb.message.bot.send_message(destinatario, testo,
                                              link_preview_options=NO_PREVIEW)
            nota = ("Prova inviata qui nel gruppo (scrivi in anonimo)"
                    if cb.from_user.id == kb.ANON_ID else "Prova inviata in privato")
            await cb.answer(nota)
        except Exception as e:
            await cb.answer(f"Invio non riuscito: {type(e).__name__}", show_alert=True)
        return
    if cosa == "reset":
        for chiave in ("punizione", "pun_gruppo", "pun_admin"):
            await db.set_setting(chiave, db.DEFAULTS[chiave])
        await cb.answer("Predefiniti ripristinati")
        return await _edit(cb.message, await _pun_text(), await _pun_kb())
    await cb.answer("Azione sconosciuta", show_alert=True)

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
```
