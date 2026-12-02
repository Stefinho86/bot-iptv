# handlers.py — parte 3/10

```
            return int(pezzi[2]), int(pezzi[3])
        except ValueError:
            pass
    if len(pezzi) >= 2:
        try:
            return int(pezzi[1]), None
        except ValueError:
            pass
    return 0, None

def _nav_pagine(prefisso, page, pagine):
    return [
        InlineKeyboardButton(text="◀️",
                             callback_data=f"{prefisso}:{max(0, page - 1)}:{page}"),
        InlineKeyboardButton(text=f"pag. {page + 1}/{pagine}",
                             callback_data=f"{prefisso}:{page}:{page}"),
        InlineKeyboardButton(text="▶️",
                             callback_data=f"{prefisso}:{min(pagine - 1, page + 1)}:{page}"),
    ]

def _numeri_pagina(prefisso, page, pagine):
    if pagine < 2 or pagine > 6:
        return None
    return [InlineKeyboardButton(text=("•" if n == page else str(n + 1)),
                                 callback_data=f"{prefisso}:{n}:{page}")
            for n in range(pagine)]

def _coda_pagina():
    return [
        [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")],
        [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
    ]

def _chiusura(prefisso, page, pagine):
    righe = []
    numeri = _numeri_pagina(prefisso, page, pagine)
    if numeri:
        righe.append(numeri)
    righe.append(_nav_pagine(prefisso, page, pagine))
    righe += _coda_pagina()
    return righe

async def _mostra_utenti(msg, page, edit=True, cb=None, nota="", ok_testo=""):
    try:
        if msg is None:
            return await _esito(cb, RuntimeError("nessun messaggio"), nota, ok_testo)
        tutti = list(await db.all_users_list(config.SUPER_ADMINS))
        tot = len(tutti)
        if not tot:
            kbd = kb.nav("a:menu")
            errore = await _pubblica(msg, "Nessun utente normale registrato.",
                                     kbd, kbd, edit)
            return await _esito(cb, errore, nota, ok_testo)
        page, pagine, righe = _taglio(tutti, page)
        inizio = page * PER_PAGE
        con_url, senza_url, voci = [], [], []
        for scarto, r in enumerate(righe, 1):
            n = inizio + scarto
            bannato = bool(r["banned"])
            link = _link(r["user_id"], r["username"])
            azione = f"lb:{'unban' if bannato else 'ban'}:{r['user_id']}:{page}"
            segno = "♻️ " if bannato else "🚫"
            voci.append(_voce(n, r, bannato))
            con_url.append([
                InlineKeyboardButton(text=_etichetta_btn(n, r), url=link),
                InlineKeyboardButton(text=segno, callback_data=azione),
            ])
            senza_url.append([
                InlineKeyboardButton(text=_etichetta_btn(n, r), callback_data="a:noop"),
                InlineKeyboardButton(text=segno, callback_data=azione),
            ])
        coda = "" if pagine > 1 else "\nUnica pagina."
        testo = (f"👤 Utenti normali: <b>{tot}</b> · pagina {page + 1}/{pagine}{coda}\n"
                 f"Tocca il numero o il nome per aprire la chat.\n\n" + "\n".join(voci))
        errore = await _pubblica(
            msg, testo,
            InlineKeyboardMarkup(inline_keyboard=con_url + _chiusura("a:u", page, pagine)),
            InlineKeyboardMarkup(inline_keyboard=senza_url + _chiusura("a:u", page, pagine)),
            edit)
        await _esito(cb, errore, nota or f"Sei già a pagina {page + 1} di {pagine}",
                     ok_testo)
    except Exception as e:
        await _avvisa(cb, e)

async def _mostra_bannati(msg, page, edit=True, cb=None, nota="", ok_testo=""):
    try:
        if msg is None:
            return await _esito(cb, RuntimeError("nessun messaggio"), nota, ok_testo)
        tutti = list(await db.banned_users_list())
        tot = len(tutti)
        if not tot:
            kbd = kb.nav("a:menu")
            errore = await _pubblica(msg, "Nessun utente bannato.", kbd, kbd, edit)
            return await _esito(cb, errore, nota, ok_testo)
        page, pagine, righe = _taglio(tutti, page)
        inizio = page * PER_PAGE
        con_url, senza_url, voci = [], [], []
        for scarto, r in enumerate(righe, 1):
            n = inizio + scarto
            link = _link(r["user_id"], r["username"])
            azione = f"lb:unban:{r['user_id']}:{page}"
            voci.append(_voce(n, r, True, r["ban_reason"] or "senza motivo"))
            con_url.append([
                InlineKeyboardButton(text=_etichetta_btn(n, r), url=link),
                InlineKeyboardButton(text="♻️ ", callback_data=azione),
            ])
            senza_url.append([
                InlineKeyboardButton(text=_etichetta_btn(n, r), callback_data="a:noop"),
                InlineKeyboardButton(text="♻️ ", callback_data=azione),
            ])
        coda = "" if pagine > 1 else "\nUnica pagina."
        testo = (f"🚫 Utenti bannati: <b>{tot}</b> · pagina {page + 1}/{pagine}{coda}\n"
                 f"Tocca il numero o il nome per aprire la chat.\n\n" + "\n".join(voci))
        errore = await _pubblica(
            msg, testo,
            InlineKeyboardMarkup(inline_keyboard=con_url + _chiusura("a:n", page, pagine)),
            InlineKeyboardMarkup(inline_keyboard=senza_url + _chiusura("a:n", page, pagine)),
            edit)
        await _esito(cb, errore, nota or f"Sei già a pagina {page + 1} di {pagine}",
                     ok_testo)
    except Exception as e:
        await _avvisa(cb, e)

async def _apri_utenti(cb, page, corrente=None):
    if not await _sono_admin(cb):
        return
    nota = f"Sei già a pagina {page + 1}" if corrente is not None and page == corrente else ""
    await _mostra_utenti(cb.message, page, edit=True, cb=cb, nota=nota)

async def _apri_bannati(cb, page, corrente=None):
    if not await _sono_admin(cb):
        return
    nota = f"Sei già a pagina {page + 1}" if corrente is not None and page == corrente else ""
    await _mostra_bannati(cb.message, page, edit=True, cb=cb, nota=nota)

@page_router.callback_query(F.data == "a:noop")
@admin_router.callback_query(F.data == "a:noop")
async def cb_noop(cb: CallbackQuery):
    await _esito(cb, None)

@page_router.callback_query(F.data == "a:allusers")
@admin_router.callback_query(F.data == "a:allusers")
async def cb_allusers(cb: CallbackQuery):
    await _apri_utenti(cb, 0)

@page_router.callback_query(F.data.startswith("a:u:"))
@admin_router.callback_query(F.data.startswith("a:u:"))
async def cb_utenti_pagina(cb: CallbackQuery):
    pagina, corrente = _coppia(cb.data)
    await _apri_utenti(cb, pagina, corrente)

@page_router.callback_query(F.data.startswith("lu"))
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
    azione, uid, page = pezzi[1], int(pezzi[2]), int(pezzi[3])
    await db.ensure_user(uid)
    if azione == "unban":
        await db.unban(uid)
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
