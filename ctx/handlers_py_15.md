# handlers.py — parte 15/23

```
                "Per più liste: portale e MAC, una lista ogni due righe, "
                "separate da una riga vuota."),
}

@admin_router.callback_query(F.data == "a:cancel")
async def add_cancel(cb: CallbackQuery, state: FSMContext):
    await cb.answer("Annullato")
    _pulisci(cb.from_user.id)
    await state.clear()
    await _edit(cb.message, await _quadro(await db.stats()), await kb.admin_menu())

@admin_router.callback_query(F.data.startswith("a:b:"))
async def cb_back(cb: CallbackQuery, state: FSMContext):
    dest = cb.data.split(":", 2)[2]
    await cb.answer("Indietro")
    if dest == "menu":
        _pulisci(cb.from_user.id)
        await state.clear()
        return await _edit(cb.message, await _quadro(await db.stats()),
                           await kb.admin_menu())
    if dest == "kinds":
        _pulisci(cb.from_user.id)
        await state.clear()
        return await _edit(cb.message, "Che tipo di lista vuoi inserire?", kb.kinds())
    if dest == "set":
        await state.clear()
        return await _edit(cb.message, "Impostazioni", await _settings_kb())
    if dest == "hist":
        await state.clear()
        return await _hist(cb.message, edit=True)
    if dest == "xserver":
        d = await state.get_data()
        d.pop("server", None)
        d.pop("username", None)
        await state.set_data(d)
        await state.set_state(Add.x_server)
        testo = ("Mandami indirizzo e porta del pannello.\n\n"
                 "Esempio: <code>http://host:8080</code>")
        return await _edit(cb.message, testo + HINT, kb.nav("a:add"))
    if dest == "xuser":
        d = await state.get_data()
        if not d.get("server"):
            await state.set_state(Add.x_server)
            testo = ("Prima l'indirizzo del pannello, poi l'utente.\n\n"
                     "Esempio: <code>http://host:8080</code>")
            return await _edit(cb.message, testo + HINT, kb.nav("a:add"))
        await state.set_state(Add.x_user)
        return await _edit(cb.message, "Ora l'utente." + HINT, kb.nav("a:b:xserver"))
    if dest == "sportal":
        d = await state.get_data()
        d.pop("portal", None)
        await state.set_data(d)
        await state.set_state(Add.s_portal)
        testo = ("Mandami indirizzo e porta del portale.\n\n"
                 "Esempio: <code>http://host:8080/c/</code>")
        return await _edit(cb.message, testo + HINT, kb.nav("a:add"))
    if dest in PROMPT:
        _pulisci(cb.from_user.id)
        passo, testo = PROMPT[dest]
        await state.update_data(kind=dest)
        await state.set_state(passo)
        return await _edit(cb.message, testo + HINT, kb.nav("a:add"))
    _pulisci(cb.from_user.id)
    await state.clear()
    await _edit(cb.message, "Che tipo di lista vuoi inserire?", kb.kinds())

@admin_router.callback_query(F.data.startswith("a:k:"))
async def cb_kind(cb: CallbackQuery, state: FSMContext):
    kind = cb.data.split(":")[2]
    if kind == "bulk":
        await cb.answer()
        await state.clear()
        await state.update_data(kind="bulk")
        await state.set_state(Add.bulk)
        await _edit(cb.message,
                    "Mandami il <b>file .txt</b>, uno <b>screenshot</b> con le liste nella "
                    "didascalia, oppure incolla il testo.\n"
                    "Riconosco Xtream, M3U e Stalker, scarto le copie e ti mostro cosa ho "
                    "trovato prima di salvare." + HINT, kb.nav("a:add"))
        return
    if kind not in PROMPT:
        await cb.answer("Scegli un tipo")
        return await _edit(cb.message, "Che tipo di lista vuoi inserire?", kb.kinds())
    await cb.answer()
    await state.clear()
    await state.update_data(kind=kind)
    passo, testo = PROMPT[kind]
    await state.set_state(passo)
    await _edit(cb.message, testo + HINT, kb.nav("a:add"))

async def _ask_confirm(target, state: FSMContext, item):
    cid = uuid.uuid4().hex[:10]
    item["uid"] = target.from_user.id
    TMP[cid] = item
    await state.update_data(kind=item["kind"])
    await state.set_state(Add.confirm)
    indietro = f"a:b:{item['kind']}"
    dup = await db.lista_simile(item["kind"], item["payload"])
    if dup:
        vecchio = {"kind": dup["kind"], "payload": json.loads(dup["payload"])}
        stato = {"free": "libera", "assigned": "già assegnata"}.get(dup["status"],
                                                                    dup["status"])
        text = (f"⚠️ <b>Attenzione: lista già presente</b>\n\n"
                f"Corrisponde alla lista <b>#{dup['id']}</b> ({stato}):\n"
                f"{preview(vecchio)}\n\n"
                f"──────────\n\n<b>Stai inserendo:</b>\n{preview(item)}\n\n"
                f"La aggiungo lo stesso?")
        kbd = kb.doppione(cid, indietro)
    else:
        text = f"Confermi questo inserimento?\n\n{preview(item)}"
        kbd = kb.confirm(cid, indietro)
    if isinstance(target, CallbackQuery):
        await target.answer()
        await _edit(target.message, text, kbd)
    else:
        await target.answer(text, reply_markup=kbd)

async def _mostra_multiplo(target, state: FSMContext, kind, items):
    cid = uuid.uuid4().hex[:10]
    MULTI[cid] = {"items": items, "kind": kind, "uid": target.from_user.id}
    await state.update_data(kind=kind)
    await state.set_state(Add.confirm)
    mostra = items[:MAX_ANTEPRIMA]
    righe = "\n\n".join(_bulk_line(n, it) for n, it in enumerate(mostra, 1))
    extra = f"\n\n… e altre {len(items) - MAX_ANTEPRIMA}" if len(items) > MAX_ANTEPRIMA else ""
    testo = (f"Ho riconosciuto <b>{len(items)}</b> liste separate:\n\n{righe}{extra}\n\n"
             f"Sono corrette? Se confermi le salvo tutte, altrimenti rimandamele.")
    if isinstance(target, CallbackQuery):
        await target.answer()
        await _edit(target.message, testo, kb.multiplo(cid, f"a:b:{kind}"))
    else:
        await target.answer(testo, reply_markup=kb.multiplo(cid, f"a:b:{kind}"))

@admin_router.message(Add.m3u, F.text)
async def add_m3u(msg: Message, state: FSMContext):
    fatte = _parse_m3u(msg.text)
    if len(fatte) > 1:
        return await _mostra_multiplo(msg, state, "m3u", fatte)
    if len(fatte) == 1:
        return await _ask_confirm(msg, state, fatte[0])
    await msg.answer("Serve un link che inizi con http. Riprova o /annulla.",
                     reply_markup=kb.nav("a:add"))

@admin_router.message(Add.x_server, F.text)
async def add_x_server(msg: Message, state: FSMContext):
    testo = msg.text or ""
    fatte = _parse_xtream(testo)
    if len(fatte) > 1:
        return await _mostra_multiplo(msg, state, "xtream", fatte)
    if len(fatte) == 1:
```
