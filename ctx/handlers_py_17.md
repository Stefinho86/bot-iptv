# handlers.py — parte 17/58

```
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
        inizio = page * PER_PAGE_MAN
        corpo, bottoni = [], []
        for scarto, r in enumerate(righe, 1):
            n = inizio + scarto
            corpo.append([str(n), _nome(r), _utente(r), str(r["user_id"]), str(r["tot"])])
            bottoni.append(InlineKeyboardButton(
                text=f"{n}.", callback_data=f"a:manu:{r['user_id']}:{page}"))
        tab = _tabella(["#", "NOME", "USERNAME", "ID", "LISTE"], corpo,
                       larghezze=[3, 18, 15, 12, 5])
        righe_kbd = [bottoni[i:i + 8] for i in range(0, len(bottoni), 8)]
        righe_kbd.append([
            InlineKeyboardButton(text="◀️" if page > 0 else "·",
                                 callback_data=f"a:man:{max(0, page - 1)}"),
            InlineKeyboardButton(text=f"pag. {page + 1}/{pagine}", callback_data="a:noop"),
            InlineKeyboardButton(text="▶️" if page + 1 < pagine else "·",
                                 callback_data=f"a:man:{min(pagine - 1, page + 1)}"),
        ])
        righe_kbd.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")])
        righe_kbd.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
        await cb.answer()
        await _edit(cb.message,
                    f"<b>🖐 Ringraziamenti manuali</b>\n\n"
                    f"Utenti con liste: <b>{len(tutti)}</b> · pagina {page + 1}/{pagine}\n"
                    f"Tocca il numero per aprire l'utente.\n\n{tab}",
                    InlineKeyboardMarkup(inline_keyboard=righe_kbd))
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
```
