# handlers.py — parte 18/23

```

    cid = uuid.uuid4().hex[:10]
    BULK[cid] = {"items": items, "sel": set(range(len(items))) - gia,
                 "dup": dup, "dub": gia, "uid": msg.from_user.id}
    await state.set_state(Add.confirm)
    testo_rip, kbd = _bulk_summary(cid)
    await msg.answer(testo_rip, reply_markup=kbd)

@admin_router.callback_query(F.data.startswith("a:bsel:"))
async def bulk_sel(cb: CallbackQuery):
    cid = cb.data.split(":")[2]
    await cb.answer()
    if cid not in BULK:
        return await cb.answer("Riepilogo scaduto", show_alert=True)
    testo, kbd = _bulk_page(cid, 0)
    await _mostra(cb, testo, kbd)

@admin_router.callback_query(F.data.startswith("a:bpg:"))
async def bulk_page(cb: CallbackQuery):
    _, _, cid, page = cb.data.split(":")
    await cb.answer()
    if cid not in BULK:
        return await cb.answer("Riepilogo scaduto", show_alert=True)
    testo, kbd = _bulk_page(cid, int(page))
    await _mostra(cb, testo, kbd)

@admin_router.callback_query(F.data.startswith("a:btg:"))
async def bulk_toggle(cb: CallbackQuery):
    _, _, cid, idx, page = cb.data.split(":")
    await cb.answer()
    d = BULK.get(cid)
    if not d:
        return await cb.answer("Riepilogo scaduto", show_alert=True)
    i = int(idx)
    if i in d["sel"]:
        d["sel"].discard(i)
    else:
        d["sel"].add(i)
    testo, kbd = _bulk_page(cid, int(page))
    await _mostra(cb, testo, kbd)

@admin_router.callback_query(F.data.startswith("a:ball:"))
async def bulk_back(cb: CallbackQuery):
    cid = cb.data.split(":")[2]
    await cb.answer()
    if cid not in BULK:
        return await cb.answer("Riepilogo scaduto", show_alert=True)
    testo, kbd = _bulk_summary(cid)
    await _mostra(cb, testo, kbd)

async def _bulk_test(msg, ids):
    ok = ko = 0
    for n, lid in enumerate(ids, 1):
        row = await db.get_list(lid)
        p = await db.payload_of(row)
        res = await test_list(row["kind"], p)
        await db.set_test(lid, res.ok, res.note)
        if res.ok:
            ok += 1
            await db.set_payload(lid, p)
        else:
            ko += 1
        if n % 10 == 0:
            try:
                await msg.edit_text(f"Test {n}/{len(ids)} — superati {ok}, falliti {ko}")
            except Exception:
                pass
    fine = (f"Test finito: {ok} superati, {ko} non superati su {len(ids)}.\n"
            f"Restano tutte in uso.")
    try:
        await msg.edit_text(fine, reply_markup=await kb.admin_menu())
    except Exception:
        try:
            await msg.answer(fine, reply_markup=await kb.admin_menu())
        except Exception:
            pass

@admin_router.callback_query(F.data.startswith("a:bok:"))
async def bulk_confirm(cb: CallbackQuery, state: FSMContext):
    cid = cb.data.split(":")[2]
    d = BULK.pop(cid, None)
    await state.clear()
    if not d:
        return await cb.answer("Riepilogo scaduto", show_alert=True)
    scelte = [d["items"][i] for i in sorted(d["sel"])]
    if not scelte:
        BULK[cid] = d
        return await cb.answer("Non hai selezionato nessuna lista", show_alert=True)
    await cb.answer()
    await _edit(cb.message, f"Salvo {len(scelte)} liste...")
    ids = []
    for it in scelte:
        lid = await db.add_list(it["kind"], it["payload"],
                                it.get("label") or "-", cb.from_user.id)
        ids.append(lid)
    await db.log(cb.from_user.id, "bulk_add", str(len(ids)))
    await _edit(cb.message, f"Salvate {len(ids)} liste. Test in corso...")
    asyncio.create_task(_bulk_test(cb.message, ids))

@admin_router.message(Command("annulla"))
async def cancel_cmd(msg: Message, state: FSMContext):
    _pulisci(msg.from_user.id)
    await state.clear()
    await msg.answer("Operazione annullata.", reply_markup=await kb.admin_menu())


# ==================== LISTE E STORICO ====================
@admin_router.message(Command("liberi"))
async def free_cmd(msg: Message, state: FSMContext):
    await state.clear()
    rows = await db.free_lists()
    if not rows:
        return await msg.answer("Nessuna lista libera. Inseriscine una con /aggiungi.",
                                reply_markup=await kb.admin_menu())
    txt = "\n".join(f"#{r['id']} · {r['kind']} · {r['label'] or '-'}" for r in rows)
    await msg.answer(f"Liste libere:\n\n{txt}", reply_markup=await kb.admin_menu())

@admin_router.callback_query(F.data == "a:free")
async def cb_free(cb: CallbackQuery):
    await cb.answer()
    await _edit(cb.message, "Quali liste libere vuoi vedere?", kb.free_kinds())

async def _show_free(cb, kind, page):
    per_page = 5
    tot = await db.count_free_kind(kind)
    if not tot:
        await _mostra(cb, "Nessuna lista libera di questo tipo.",
                      await kb.admin_menu())
        return
    pagine = max(1, (tot - 1) // per_page + 1)
    page = max(0, min(page, pagine - 1))
    inizio = page * per_page
    righe = await db.free_lists_kind(kind, inizio, per_page)
    sel = DSEL.setdefault(cb.from_user.id, set())
    blocchi, bottoni = [], []
    for n, r in enumerate(righe, inizio + 1):
        p = await db.payload_of(r)
        if r["kind"] == "xtream":
            corpo = (f"<b>#{n}</b> · XTREAM · user <code>{p['username']}</code> · "
                     f"pass <code>{p['password']}</code>\n<code>{p['server']}</code>")
            etichetta = p.get("username") or "xtream"
        elif r["kind"] == "stalker":
            corpo = (f"<b>#{n}</b> · STALKER · MAC <code>{p['mac']}</code>\n"
                     f"<code>{p['portal']}</code>")
            etichetta = p.get("mac") or "stalker"
        else:
            corpo = f"<b>#{n}</b> · M3U\n<code>{p['url']}</code>"
            etichetta = p.get("url") or "m3u"
        blocchi.append(corpo)
        segno = "✅" if r["id"] in sel else "🗑"
```
