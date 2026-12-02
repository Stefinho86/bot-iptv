# handlers.py — parte 19/23

```
    valide = sum(1 for r in rows if not r.get("scadenza") or r["scadenza"] > adesso)
    testa = (f"<b>📋 Liste libere</b> · {len(rows)} totali · "
             f"{valide} valide · {len(rows) - valide} scadute")
    await msg.answer(f"{testa}\n\n{tab}", reply_markup=await kb.admin_menu())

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
    tabella, dettagli, bottoni = [], [], []
    for n, r in enumerate(righe, inizio + 1):
        p = await db.payload_of(r)
        if r["kind"] == "xtream":
            etichetta = p.get("username") or "xtream"
            dettagli.append(
                f"<b>#{n}</b> <code>{_esc(p.get('server', ''))}</code> · "
                f"user <code>{_esc(p.get('username', ''))}</code> · "
                f"pass <code>{_esc(p.get('password', ''))}</code>")
        elif r["kind"] == "stalker":
            etichetta = p.get("mac") or "stalker"
            dettagli.append(
                f"<b>#{n}</b> <code>{_esc(p.get('mac', ''))}</code> · "
                f"<code>{_esc(p.get('portal', ''))}</code>")
        else:
            etichetta = p.get("url") or "m3u"
            dettagli.append(f"<b>#{n}</b> <code>{_esc(etichetta)}</code>")
        tabella.append([str(n), r["kind"], etichetta, _giorni_residui(r.get("scadenza"))])
        segno = "✅" if r["id"] in sel else "🗑"
        bottoni.append([InlineKeyboardButton(
            text=f"{segno} #{n} {etichetta[:24]}",
            callback_data=f"a:dtg:{r['id']}:{kind or 'all'}:{page}")])
    tab = _tabella(["#", "TIPO", "ETICHETTA", "SCAD."], tabella,
                   larghezze=[3, 7, 24, 13])
    nav = [
        InlineKeyboardButton(text="◀️" if page > 0 else "·",
                             callback_data=f"a:fp:{kind or 'all'}:{max(0, page - 1)}"),
        InlineKeyboardButton(text=f"{page + 1}/{pagine}", callback_data="a:noop"),
        InlineKeyboardButton(
            text="▶️" if (page + 1) * per_page < tot else "·",
            callback_data=f"a:fp:{kind or 'all'}:{min(pagine - 1, page + 1)}"),
    ]
    coda = []
    if sel:
        coda.append([InlineKeyboardButton(
            text=f"🗑 ELIMINA SELEZIONATE ({len(sel)})",
            callback_data=f"a:ddel:{kind or 'all'}:{page}")])
    coda.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:free")])
    coda.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    testa = f"<b>📋 Libere</b> · {tot} · pagina {page + 1}/{pagine}"
    await _mostra(cb, f"{testa}\n\n{tab}\n\n" + "\n".join(dettagli),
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
    filtro, pagina = "all", 0
    if len(pezzi) > 2:
        if pezzi[2] in FILTRI_NOMI:
            filtro = pezzi[2]
            if len(pezzi) > 3 and pezzi[3].isdigit():
                pagina = int(pezzi[3])
        elif pezzi[2].isdigit():
            pagina = int(pezzi[2])
    await cb.answer()
    await _hist(cb.message, filtro, pagina, edit=True)


@admin_router.callback_query(F.data.startswith("a:rev:"))
async def revoke_cb(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    aid, filtro, page = None, "all", 0
    if len(pezzi) > 2 and pezzi[2].isdigit():
        aid = int(pezzi[2])
    if len(pezzi) > 3 and pezzi[3] in FILTRI_NOMI:
        filtro = pezzi[3]
    if len(pezzi) > 4 and pezzi[4].isdigit():
        page = int(pezzi[4])
    row = await db.revoke(aid) if aid else None
    await cb.answer("Revocata" if row else "Non trovata")
    if row:
        await db.log(cb.from_user.id, "revoca", str(row["id"]))
    await _hist(cb.message, filtro, page, edit=True)
```
