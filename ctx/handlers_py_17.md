# handlers.py — parte 17/58

```

@admin_router.callback_query(F.data.startswith("a:man:"))
async def cb_man_pagina(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    try:
        pagina = int(pezzi[2])
    except (IndexError, ValueError):
        pagina = 0
    await _man_utenti(cb, pagina)

async def _man_utenti(cb, page):
    try:
        tutti = list(await db.utenti_con_assegnazioni())
        if not tutti:
            await cb.answer()
            return await _edit(cb.message, "Nessuna assegnazione registrata.",
                               kb.nav("a:menu"))
        page, pagine, righe = _taglio(tutti, page, PER_PAGE_MAN)
        bottoni = []
        for r in righe:
            nome = _nome(r)
            if len(nome) > 18:
                nome = nome[:17] + "…"
            u = _pulisci_user(r["username"])
            utente = f"@{u}" if u else "no user"
            bottoni.append([InlineKeyboardButton(
                text=f"{nome} · {utente} · {r['tot']}",
                callback_data=f"a:manu:{r['user_id']}:{page}")])
        sinistra = f"a:man:{page - 1}:{page}" if page > 0 else "a:noop"
        destra = f"a:man:{page + 1}:{page}" if page + 1 < pagine else "a:noop"
        bottoni.append([
            InlineKeyboardButton(text="◀️ " if page > 0 else "·", callback_data=sinistra),
            InlineKeyboardButton(text=f"pag. {page + 1}/{pagine}", callback_data="a:noop"),
            InlineKeyboardButton(text="▶️ " if page + 1 < pagine else "·",
                                 callback_data=destra),
        ])
        bottoni.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")])
        bottoni.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
        await cb.answer()
        await _edit(cb.message,
                    f"<b>🖐 Ringraziamenti manuali</b>\n\n"
                    f"Utenti con liste: <b>{len(tutti)}</b> · pagina {page + 1}/{pagine}\n"
                    f"Scegli l'utente, poi la lista, poi lo stato.",
                    InlineKeyboardMarkup(inline_keyboard=bottoni))
    except Exception as e:
        await _avvisa(cb, e)

@admin_router.callback_query(F.data.startswith("a:manu:"))
async def cb_man_utente(cb: CallbackQuery):
    try:
        _, _, uid, page = cb.data.split(":")
        uid = int(uid)
        righe = await db.assegnazioni_utente(uid)
        utente = await db.get_user(uid)
        bottoni = []
        for r in righe:
            segno = _stato_thanks(r)[:2]
            bottoni.append([InlineKeyboardButton(
                text=f"{segno} #{r['id']} · {_ora(r['assigned_at'], '%d/%m %H:%M')} · "
                     f"L#{r['list_id']} {r['kind']}",
```
