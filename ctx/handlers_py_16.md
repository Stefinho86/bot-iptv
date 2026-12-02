# handlers.py — parte 16/23

```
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
        return await _ask_confirm(msg, state, fatte[0])
    s = testo.strip()
    if not s.startswith("http"):
        s = "http://" + s
    if not re.match(r"^https?://[^\s/]+", s):
        return await msg.answer("Indirizzo non valido. Esempio: http://host:8080",
                                reply_markup=kb.nav("a:add"))
    await state.update_data(server=s.rstrip("/"))
    await state.set_state(Add.x_user)
    await msg.answer("Ora l'utente.", reply_markup=kb.nav("a:b:xserver"))

@admin_router.message(Add.x_user, F.text)
async def add_x_user(msg: Message, state: FSMContext):
    u = (msg.text or "").strip()
    if not u or " " in u:
        return await msg.answer("Utente non valido: niente spazi.",
                                reply_markup=kb.nav("a:b:xserver"))
    await state.update_data(username=u)
    await state.set_state(Add.x_pass)
    await msg.answer("Ora la password.", reply_markup=kb.nav("a:b:xuser"))

@admin_router.message(Add.x_pass, F.text)
async def add_x_pass(msg: Message, state: FSMContext):
    p = (msg.text or "").strip()
    if not p or " " in p:
        return await msg.answer("Password non valida: niente spazi.",
                                reply_markup=kb.nav("a:b:xuser"))
    d = await state.get_data()
    if not d.get("server") or not d.get("username"):
        await state.set_state(Add.x_server)
        return await msg.answer("Dati incompleti: rimandami indirizzo, utente e password.",
                                reply_markup=kb.nav("a:add"))
    item = {"kind": "xtream", "label": d["server"],
            "payload": {"server": d["server"], "username": d["username"],
                        "password": p}}
    await _ask_confirm(msg, state, item)

@admin_router.message(Add.s_portal, F.text)
async def add_s_portal(msg: Message, state: FSMContext):
    testo = msg.text or ""
    fatte = _parse_stalker(testo)
    if len(fatte) > 1:
        return await _mostra_multiplo(msg, state, "stalker", fatte)
    if len(fatte) == 1:
        return await _ask_confirm(msg, state, fatte[0])
    s = testo.strip()
    if not s.startswith("http"):
        s = "http://" + s
    if not re.match(r"^https?://[^\s/]+", s):
        return await msg.answer("Indirizzo non valido. Esempio: http://host:8080/c/",
                                reply_markup=kb.nav("a:add"))
    await state.update_data(portal=s.rstrip("/"))
    await state.set_state(Add.s_mac)
    await msg.answer("Ora il MAC address.\n\nEsempio: <code>00:1A:79:12:34:56</code>",
                     reply_markup=kb.nav("a:b:sportal"))

@admin_router.message(Add.s_mac, F.text)
async def add_s_mac(msg: Message, state: FSMContext):
    m = (msg.text or "").strip().upper().replace("-", ":")
    if not MAC_RE.match(m):
        return await msg.answer("MAC non valido. Formato: 00:1A:79:12:34:56",
                                reply_markup=kb.nav("a:b:sportal"))
    d = await state.get_data()
    if not d.get("portal"):
        await state.set_state(Add.s_portal)
        return await msg.answer("Dati incompleti: rimandami portale e MAC.",
                                reply_markup=kb.nav("a:add"))
    item = {"kind": "stalker", "label": d["portal"],
            "payload": {"portal": d["portal"], "mac": m}}
    await _ask_confirm(msg, state, item)

@admin_router.message(StateFilter(Add.m3u, Add.x_server, Add.x_user, Add.x_pass,
                                  Add.s_portal, Add.s_mac, Add.confirm), F.photo)
async def add_foto_reject(msg: Message):
    await msg.answer("Qui accetto solo testo o copia-incolla.\n"
                     "Per una foto o un file usa /aggiungi e scegli «Aggiungi foto/txt».",
                     reply_markup=kb.nav("a:add"))

@admin_router.message(Add.confirm, F.text)
async def confirm_text(msg: Message, state: FSMContext):
    kind = (await state.get_data()).get("kind")
    testo = msg.text or ""
    if kind == "xtream":
        fatte = _parse_xtream(testo)
    elif kind == "stalker":
        fatte = _parse_stalker(testo)
    elif kind == "m3u":
        fatte = _parse_m3u(testo)
    else:
        fatte = _parse_m3u(testo) + _parse_xtream(testo) + _parse_stalker(testo)
    if not fatte:
        return await msg.answer("Non ho riconosciuto liste. Rimandamele oppure /annulla.",
                                reply_markup=kb.nav("a:add"))
    if len(fatte) == 1:
        return await _ask_confirm(msg, state, fatte[0])
    await _mostra_multiplo(msg, state, kind or fatte[0]["kind"], fatte)

@admin_router.callback_query(F.data.startswith("a:mok:"))
async def multi_ok(cb: CallbackQuery, state: FSMContext):
    cid = cb.data.split(":")[2]
    d = MULTI.pop(cid, None)
    await state.clear()
    if not d:
        return await cb.answer("Elenco scaduto, rimanda le liste", show_alert=True)
    await cb.answer()
    await _edit(cb.message, f"Salvo {len(d['items'])} liste...")
    ids = []
    for it in d["items"]:
        lid = await db.add_list(it["kind"], it["payload"],
                                it.get("label") or "-", cb.from_user.id)
        ids.append(lid)
    await db.log(cb.from_user.id, "bulk_add", str(len(ids)))
    await _edit(cb.message, f"Salvate {len(ids)} liste. Test in corso...")
    asyncio.create_task(_bulk_test(cb.message, ids))

@admin_router.callback_query(F.data.startswith("a:mredo:"))
async def multi_redo(cb: CallbackQuery, state: FSMContext):
    cid = cb.data.split(":")[2]
    d = MULTI.pop(cid, None)
    if not d:
        return await cb.answer("Elenco scaduto", show_alert=True)
    kind = d["kind"]
    if kind not in PROMPT:
```
