# handlers.py — parte 19/23

```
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
        who = f"@{r['username']}" if r["username"] else (
            _nome(r) if r["full_name"] else str(r["user_id"]))
        if len(who) > 20:
            who = who[:19] + "…"
        when = _ora(r["assigned_at"], "%d/%m %H:%M")
        blocchi.append(f"<b>#{r['id']}</b> · {when}\n"
                       f"L#{r['list_id']} · <i>{_esc(r['kind'] or '?')}</i> · {_esc(who)}\n"
                       f"→ {_stato_thanks(r)}")
    bottoni = []
    for r in fetta:
        if r["revoked"]:
            continue
        bottoni.append([InlineKeyboardButton(text=f"↩️ Revoca #{r['id']}",
                                             callback_data=f"a:rev:{r['id']}:{page}")])
    nav = [
        InlineKeyboardButton(text="◀️" if page > 0 else "·",
                             callback_data=f"a:hist:{max(0, page - 1)}"),
        InlineKeyboardButton(text=f"pag. {page + 1}/{pagine}", callback_data="a:noop"),
        InlineKeyboardButton(text="▶️" if page + 1 < pagine else "·",
                             callback_data=f"a:hist:{min(pagine - 1, page + 1)}"),
    ]
    bottoni.append(nav)
    bottoni.append([InlineKeyboardButton(text="🖐 Ringraziamenti",
                                         callback_data="a:man")])
    bottoni.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")])
    bottoni.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    testo = (f"<b>📤 Assegnazioni</b> · {tot} totali · pagina {page + 1}/{pagine}\n"
             f"✅ {st['si']} · ⏳ {st['attesa']} · ❌ {st['no']} · 🚫 {st['rev']}\n"
             f"──────────\n\n" + "\n\n".join(blocchi))
    kbd = InlineKeyboardMarkup(inline_keyboard=bottoni)
    if edit:
        return await _edit(target, testo, kbd)
    await target.answer(testo, reply_markup=kbd)

@admin_router.callback_query(F.data.startswith("a:rev:"))
async def revoke_cb(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    try:
        aid = int(pezzi[2])
        page = int(pezzi[3])
    except (IndexError, ValueError):
        aid, page = int(pezzi[2]), 0
    row = await db.revoke(aid)
    await cb.answer("Revocata" if row else "Non trovata")
    if row:
        await db.log(cb.from_user.id, "revoca", str(row["id"]))
    await _hist(cb.message, edit=True, page=page)

@admin_router.message(Command("revoca"))
async def revoca_cmd(msg: Message, state: FSMContext):
```
