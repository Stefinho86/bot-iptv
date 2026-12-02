# handlers.py — parte 8/10

```
    anteprima = "\n".join(_bulk_line(n, it) for n, it in enumerate(items[:10], 1))
    extra = f"\n… e altre {len(items) - 10}" if len(items) > 10 else ""
    dup = f" ({d['dup']} duplicate scartate)" if d.get("dup") else ""
    gia = ""
    if d.get("dub"):
        gia = (f"\n⚠️ <b>{len(d['dub'])}</b> risultano già in archivio: sono "
               f"deselezionate, riattivabili da «Scegli quali».")
    testo = (f"Ho letto il contenuto e riconosciuto <b>{len(items)}</b> liste valide{dup}:\n"
             f"{righe}\n\n<b>Anteprima</b>\n{anteprima}{extra}{gia}\n\n"
             f"Posso salvarle tutte, oppure scegli tu quali tenere.")
    kbd = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"✅ SALVA TUTTE ({len(items)})",
                              callback_data=f"a:bok:{cid}")],
        [InlineKeyboardButton(text="☑️ SCEGLI QUALI", callback_data=f"a:bsel:{cid}")],
        [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:add")],
        [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
        [InlineKeyboardButton(text="❌ Annulla", callback_data="a:cancel")],
    ])
    return testo, kbd

def _bulk_page(cid, page):
    d = BULK[cid]
    items = d["items"]
    sel = d["sel"]
    dub = d.get("dub") or set()
    pagine = max(1, (len(items) - 1) // BULK_PER_PAGE + 1)
    page = max(0, min(page, pagine - 1))
    inizio = page * BULK_PER_PAGE
    righe = []
    for i in range(inizio, min(inizio + BULK_PER_PAGE, len(items))):
        segno = "🔁 " if i in dub else ""
        righe.append(segno + _bulk_line(i + 1, items[i]))
    testo = (f"<b>Scegli quali salvare</b> — pagina {page + 1}/{pagine}\n"
             f"Selezionate: {len(sel)} su {len(items)}\n"
             f"🔁 = già presente in archivio\n\n" + "\n".join(righe))
    kbd = []
    for i in range(inizio, min(inizio + BULK_PER_PAGE, len(items))):
        kbd.append([InlineKeyboardButton(text=("✅ " if i in sel else "⬜ ") + str(i + 1),
                                         callback_data=f"a:btg:{cid}:{i}:{page}")])
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"a:bpg:{cid}:{page - 1}"))
    nav.append(InlineKeyboardButton(text=f"{page + 1}/{pagine}", callback_data="a:noop"))
    if (page + 1) * BULK_PER_PAGE < len(items):
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"a:bpg:{cid}:{page + 1}"))
    kbd.append(nav)
    kbd.append([InlineKeyboardButton(text=f"💾 SALVA SELEZIONATE ({len(sel)})",
                                     callback_data=f"a:bok:{cid}")])
    kbd.append([InlineKeyboardButton(text="⬅️ Riepilogo", callback_data=f"a:ball:{cid}")])
    kbd.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    return testo, InlineKeyboardMarkup(inline_keyboard=kbd)

@admin_router.message(Add.bulk, F.document | F.photo | F.text)
async def bulk_input(msg: Message, state: FSMContext):
    testo = ""
    if msg.document:
        nome = (msg.document.file_name or "").lower()
        if not nome.endswith((".txt", ".m3u", ".m3u8")):
            return await msg.answer("Mandami un file .txt, .m3u o .m3u8",
                                    reply_markup=kb.nav("a:add"))
        buf = io.BytesIO()
        await msg.bot.download(msg.document, destination=buf)
        testo = buf.getvalue().decode("utf-8", errors="ignore")
    elif msg.photo:
        buf = io.BytesIO()
        await msg.bot.download(msg.photo[-1], destination=buf)
        try:
            letto = await asyncio.to_thread(ocr_bytes, buf.getvalue())
        except Exception as e:
            return await msg.answer(
                f"OCR in errore: {type(e).__name__}: {e}\n"
                f"binario: {shutil.which('tesseract')}", reply_markup=kb.nav("a:add"))
        testo = (msg.caption or "") + "\n" + letto
        if not letto.strip() and not (msg.caption or "").strip():
            return await msg.answer("Ho ricevuto la foto ma non ci ho letto niente. "
                                    "Prova a mandarla come .txt o più dritta.",
                                    reply_markup=kb.nav("a:add"))
    else:
        testo = msg.text or ""

    grezzi = detect_many(testo)
    if not grezzi:
        return await msg.answer("Non ho trovato nessuna lista riconoscibile. Riprova o /annulla.",
                                reply_markup=kb.nav("a:add"))

    visti, items, dup = set(), [], 0
    for it in grezzi:
        p = it["payload"]
        chiave = (it["kind"], p.get("server"), p.get("url"), p.get("portal"),
                  p.get("username"), p.get("password"), p.get("mac"))
        if chiave in visti:
            dup += 1
            continue
        visti.add(chiave)
        items.append(it)

    gia = set()
    for i, it in enumerate(items):
        if await db.lista_simile(it["kind"], it["payload"]):
            gia.add(i)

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
        bottoni.append([InlineKeyboardButton(
            text=f"{segno} #{n} {etichetta[:24]}",
            callback_data=f"a:dtg:{r['id']}:{kind or 'all'}:{page}")])
    nav = []
    nav.append(InlineKeyboardButton(
        text="◀️" if page > 0 else "·",
        callback_data=f"a:fp:{kind or 'all'}:{max(0, page - 1)}"))
    nav.append(InlineKeyboardButton(text=f"{page + 1}/{pagine}", callback_data="a:noop"))
    nav.append(InlineKeyboardButton(
        text="▶️" if (page + 1) * per_page < tot else "·",
        callback_data=f"a:fp:{kind or 'all'}:{min(pagine - 1, page + 1)}"))
    coda = []
    if sel:
        coda.append([InlineKeyboardButton(
            text=f"🗑 ELIMINA SELEZIONATE ({len(sel)})",
            callback_data=f"a:ddel:{kind or 'all'}:{page}")])
    coda.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:free")])
    coda.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    await _mostra(cb, "\n\n".join(blocchi),
                  InlineKeyboardMarkup(inline_keyboard=[nav] + bottoni + coda))

@admin_router.callback_query(F.data.in_({"a:freem3u", "a:freextream",
                                         "a:freestalker", "a:freeall"}))
async def cb_free_kind(cb: CallbackQuery):
    await cb.answer()
    kind = {"a:freem3u": "m3u", "a:freextream": "xtream",
            "a:freestalker": "stalker", "a:freeall": None}[cb.data]
    await _show_free(cb, kind, 0)

@admin_router.callback_query(F.data.startswith("a:fp:"))
async def cb_free_page(cb: CallbackQuery):
    await cb.answer()
    _, _, k, page = cb.data.split(":")
    await _show_free(cb, None if k == "all" else k, int(page))

@admin_router.callback_query(F.data.startswith("a:dtg:"))
async def cb_del_toggle(cb: CallbackQuery):
    await cb.answer()
    _, _, lid, kind, page = cb.data.split(":")
    sel = DSEL.setdefault(cb.from_user.id, set())
    if int(lid) in sel:
        sel.discard(int(lid))
    else:
        sel.add(int(lid))
    await _show_free(cb, None if kind == "all" else kind, int(page))

@admin_router.callback_query(F.data.startswith("a:ddel:"))
async def cb_del_selected(cb: CallbackQuery):
    _, _, kind, page = cb.data.split(":")
    sel = DSEL.get(cb.from_user.id, set())
    if not sel:
        return await cb.answer("Nessuna lista selezionata", show_alert=True)
    await cb.answer()
    fatte = 0
    for lid in list(sel):
        if await db.del_list(lid):
            fatte += 1
    DSEL[cb.from_user.id] = set()
    await db.log(cb.from_user.id, "del_lists", str(fatte))
    await _edit(cb.message, f"🗑 Eliminate {fatte} liste.\n\nPannello:",
                await kb.admin_menu())

@admin_router.message(Command("assegnazioni"))
async def hist_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    pagina = int(p[1]) - 1 if len(p) > 1 and p[1].strip().isdigit() else 0
    await _hist(msg, page=max(0, pagina))

@admin_router.callback_query(F.data == "a:hist")
async def cb_hist(cb: CallbackQuery):
    await cb.answer()
    await _hist(cb.message, edit=True)

@admin_router.callback_query(F.data.startswith("a:hist:"))
async def cb_hist_page(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    try:
        pagina = int(pezzi[2])
    except (IndexError, ValueError):
        pagina = 0
    await cb.answer()
    await _hist(cb.message, edit=True, page=pagina)

async def _hist(target, edit=False, page=0):
    tot = await db.count_assignments()
    if not tot:
        testo = "Nessuna assegnazione registrata."
        kbd = kb.nav("a:menu")
        if edit:
            return await _edit(target, testo, kbd)
        return await target.answer(testo, reply_markup=kbd)
    pagine = max(1, (tot - 1) // PER_PAGE_HIST + 1)
    page = max(0, min(int(page), pagine - 1))
    fetta = await db.assignments_page(page * PER_PAGE_HIST, PER_PAGE_HIST)
    inizio = page * PER_PAGE_HIST
    st = await db.assignments_stats()
    blocchi = []
    for scarto, r in enumerate(fetta, 1):
        n = inizio + scarto
```
