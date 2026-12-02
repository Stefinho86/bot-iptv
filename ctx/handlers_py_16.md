# handlers.py — parte 16/22

```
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
        await cb.answer("Scegli un tipo")
        await state.clear()
        return await _edit(cb.message, "Che tipo di lista vuoi inserire?", kb.kinds())
    await cb.answer("Rimanda le liste")
    passo, testo = PROMPT[kind]
    await state.update_data(kind=kind)
    await state.set_state(passo)
    await _edit(cb.message, testo + HINT, kb.nav("a:add"))

@admin_router.callback_query(F.data.startswith("a:ok:"))
async def add_confirm(cb: CallbackQuery, state: FSMContext):
    cid = cb.data.split(":")[2]
    item = TMP.get(cid)
    if not item:
        await state.clear()
        return await cb.answer("Anteprima scaduta, rifai l'inserimento", show_alert=True)
    await cb.answer()
    await _edit(cb.message, "Sto testando la lista, attendi...")
    res = await test_list(item["kind"], item["payload"])
    if res.frame:
        res.frame.unlink(missing_ok=True)
    if res.ok:
        TMP.pop(cid, None)
        await state.clear()
        lid = await db.add_list(item["kind"], item["payload"],
                                item.get("label") or "-", cb.from_user.id)
        await db.set_test(lid, True, res.note)
        await db.log(cb.from_user.id, "add", f"{lid} {item['kind']}")
        return await _edit(cb.message,
                           f"Salvata-lista #{lid} ({item['kind']}).\nTest superato.",
                           await kb.admin_menu())
    # test fallito: si resta in Add.confirm, così puoi rimandare la lista o forzare
    await state.update_data(kind=item["kind"])
    await state.set_state(Add.confirm)
    await _edit(cb.message,
                f"Test <b>non superato</b>: {res.note}\n\n{preview(item)}\n\n"
                f"Vuoi inserirla ugualmente?",
                kb.force(cid, f"a:b:{item['kind']}"))

@admin_router.callback_query(F.data.startswith("a:force:"))
async def add_force(cb: CallbackQuery, state: FSMContext):
    cid = cb.data.split(":")[2]
    item = TMP.pop(cid, None)
    if not item:
        await state.clear()
        return await cb.answer("Anteprima scaduta", show_alert=True)
    await cb.answer()
    await state.clear()
    lid = await db.add_list(item["kind"], item["payload"],
                            item.get("label") or "-", cb.from_user.id)
    await db.set_test(lid, False, "inserita senza test superato")
    await db.log(cb.from_user.id, "add", f"{lid} {item['kind']} forzata")
    await _edit(cb.message,
```
