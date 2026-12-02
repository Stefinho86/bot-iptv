# handlers.py — parte 17/23

```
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
```
