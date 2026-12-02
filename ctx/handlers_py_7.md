# handlers.py — parte 7/22

```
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
        await _edit(cb.message,
                    f"<b>Assegnazione #{aid}</b>\n\n"
                    f"Lista: L#{r['list_id']}\n"
                    f"Data: {_ora(r['assigned_at'])}\n"
                    f"Stato attuale: {_stato_thanks(r)}\n\n"
                    f"Scegli il nuovo stato.",
                    InlineKeyboardMarkup(inline_keyboard=bottoni))
    except Exception as e:
        await _avvisa(cb, e)

@admin_router.callback_query(F.data.startswith("a:manset:"))
async def cb_man_set(cb: CallbackQuery):
    try:
        _, _, aid, si, uid = cb.data.split(":")
        aid, uid, si = int(aid), int(uid), si == "1"
        await db.set_thanked(aid, si)
        await db.log(cb.from_user.id, "thanks_man",
                     f"assegnazione {aid} -> {'si' if si else 'no'}")
        r = await db.get_assignment(aid)
        bottoni = [
            [InlineKeyboardButton(text="✅ SEGNA RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:1:{uid}")],
            [InlineKeyboardButton(text="❌ SEGNA NON RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:0:{uid}")],
            [InlineKeyboardButton(text="⬅️ Indietro", callback_data=f"a:manu:{uid}:0")],
            [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
        ]
        await cb.answer("Ringraziato" if si else "Non ringraziato")
        await _edit(cb.message,
                    f"<b>Assegnazione #{aid}</b>\n\n"
                    f"Lista: L#{r['list_id']}\n"
                    f"Data: {_ora(r['assigned_at'])}\n"
                    f"Stato attuale: {_stato_thanks(r)}",
                    InlineKeyboardMarkup(inline_keyboard=bottoni))
    except Exception as e:
        await _avvisa(cb, e)

# ==================== VERIFICA ANONIMI ====================
async def _ask_verify(target, bot, edit=False):
    me = await bot.me()
    tok = kb.new_token(target.chat.id)
    url = f"https://t.me/{me.username}?start=verif_{tok}"
    kbd = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Verifica ora", url=url)],
        [InlineKeyboardButton(text="🔄 Ho verificato", callback_data="v:check")],
    ])
    testo = ("Stai scrivendo in <b>anonimo</b>, quindi non so chi sei.\n\n"
             "Premi «Verifica ora»: si apre la chat privata, premi START e la verifica "
             "si completa da sola. Vale in modo permanente finché resti admin.")
    if edit:
        await _edit(target, testo, kbd)
    else:
        await target.answer(testo, reply_markup=kbd)
```
