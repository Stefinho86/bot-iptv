# handlers.py — parte 7/23

```
@admin_router.callback_query(F.data.startswith("lu"))
async def cb_utenti_vecchio(cb: CallbackQuery):
    pagina, corrente = _coppia(cb.data)
    await _apri_utenti(cb, pagina, corrente)

@page_router.callback_query(F.data == "a:banned")
@admin_router.callback_query(F.data == "a:banned")
async def cb_banned(cb: CallbackQuery):
    await _apri_bannati(cb, 0)

@page_router.callback_query(F.data.startswith("a:n:"))
@admin_router.callback_query(F.data.startswith("a:n:"))
async def cb_bannati_pagina(cb: CallbackQuery):
    pagina, corrente = _coppia(cb.data)
    await _apri_bannati(cb, pagina, corrente)

@page_router.callback_query(F.data.startswith("lp"))
@admin_router.callback_query(F.data.startswith("lp"))
async def cb_bannati_vecchio(cb: CallbackQuery):
    pagina, corrente = _coppia(cb.data)
    await _apri_bannati(cb, pagina, corrente)

@page_router.callback_query(F.data.startswith("lb:"))
@admin_router.callback_query(F.data.startswith("lb:"))
async def cb_lista_ban(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    if len(pezzi) < 4:
        return await cb.answer("Pulsante non valido", show_alert=True)
    try:
        uid, page = int(pezzi[2]), int(pezzi[3])
    except ValueError:
        return await cb.answer("Pulsante non valido", show_alert=True)
    azione = pezzi[1]
    await db.ensure_user(uid)
    if azione == "unban":
        await db.unban(uid)
        await db.log(cb.from_user.id, "unban", str(uid))
        ok = "Sbloccato"
    else:
        await db.ban(uid, "deciso da admin")
        await db.log(cb.from_user.id, "ban", str(uid))
        ok = "Bannato"
    await _mostra_utenti(cb.message, page, edit=True, cb=cb, ok_testo=ok)

# ==================== RINGRAZIAMENTI MANUALI ====================
def _stato_thanks(r):
    if r["revoked"]:
        return "🚫 revocata"
    if r["thanked_at"]:
        return f"✅ ringraziato {_ora(r['thanked_at'], '%H:%M')}"
    if r["thanks_deadline"]:
        manca = (r["thanks_deadline"] - dt.datetime.now(dt.timezone.utc)).total_seconds()
        if manca > 0:
            return f"⏳ mancano {max(1, int(manca // 60))}m"
        return "❌ non ringraziato"
    return "—"

@admin_router.callback_query(F.data == "a:man")
async def cb_man(cb: CallbackQuery):
    await _man_utenti(cb, 0)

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
                callback_data=f"a:manl:{r['id']}:{uid}")])
        bottoni.append([InlineKeyboardButton(text="⬅️ Indietro",
                                             callback_data=f"a:man:{page}:{page}")])
        bottoni.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
        chi = _nome(utente) if utente else str(uid)
        await cb.answer()
        await _edit(cb.message,
                    f"<b>🖐 {_esc(chi)}</b> · ID <code>{uid}</code>\n\n"
                    f"Liste prese: <b>{len(righe)}</b>. Scegline una per cambiarne lo stato.",
                    InlineKeyboardMarkup(inline_keyboard=bottoni))
    except Exception as e:
        await _avvisa(cb, e)

@admin_router.callback_query(F.data.startswith("a:manl:"))
async def cb_man_lista(cb: CallbackQuery):
    try:
        _, _, aid, uid = cb.data.split(":")
        aid, uid = int(aid), int(uid)
        r = await db.get_assignment(aid)
        if not r:
            return await cb.answer("Assegnazione non trovata", show_alert=True)
        bottoni = [
            [InlineKeyboardButton(text="✅ SEGNA RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:1:{uid}")],
            [InlineKeyboardButton(text="❌ SEGNA NON RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:0:{uid}")],
            [InlineKeyboardButton(text="⬅️ Indietro", callback_data=f"a:manu:{uid}:0")],
            [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
        ]
        await cb.answer()
```
