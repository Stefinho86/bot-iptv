# handlers.py — parte 7/10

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
                f"Salvata ugualmente-lista #{lid} ({item['kind']}).",
                await kb.admin_menu())

# ---- import massivo da txt ----
def _bulk_line(n, it):
    p = it["payload"]
    if it["kind"] == "xtream":
        return (f"{n}. <b>XT</b>\n"
                f"user: <code>{p['username']}</code>\n"
                f"pass: <code>{p['password']}</code>\n"
                f"<code>{p['server']}</code>")
    if it["kind"] == "stalker":
        return f"{n}. <b>ST</b> <code>{p['mac']}</code> · <code>{p['portal']}</code>"
    return f"{n}. <b>M3U</b>\n<code>{p['url']}</code>"

BULK_PER_PAGE = 10

def _bulk_summary(cid):
    d = BULK[cid]
    items = d["items"]
    per_tipo = {}
    for it in items:
        per_tipo[it["kind"]] = per_tipo.get(it["kind"], 0) + 1
    righe = "\n".join(f"• {k}: {v}" for k, v in sorted(per_tipo.items()))
```
