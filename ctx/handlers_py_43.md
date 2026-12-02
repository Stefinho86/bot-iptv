# handlers.py — parte 43/56

```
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
```
