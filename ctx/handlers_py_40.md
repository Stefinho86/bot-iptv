# handlers.py — parte 40/58

```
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
```
