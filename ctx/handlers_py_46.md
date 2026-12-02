# handlers.py — parte 46/58

```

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
```
