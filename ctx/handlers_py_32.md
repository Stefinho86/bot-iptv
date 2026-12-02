# handlers.py — parte 32/58

```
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
```
