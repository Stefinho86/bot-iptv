# handlers.py — parte 6/23

```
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
        con_url, senza_url, corpo = [], [], []
        for scarto, r in enumerate(righe, 1):
            n = inizio + scarto
            bannato = bool(r["banned"])
            link = _link(r["user_id"], r["username"])
            azione = f"lb:{'unban' if bannato else 'ban'}:{r['user_id']}:{page}"
            segno = "♻️" if bannato else "🚫"
            corpo.append([str(n), _nome(r), _utente(r), str(r["user_id"]), segno])
            con_url.append([
                InlineKeyboardButton(text=_etichetta_btn(n, r), url=link),
                InlineKeyboardButton(text=segno, callback_data=azione),
            ])
            senza_url.append([
                InlineKeyboardButton(text=_etichetta_btn(n, r), callback_data="a:noop"),
                InlineKeyboardButton(text=segno, callback_data=azione),
            ])
        tab = _tabella(["#", "NOME", "USERNAME", "ID", "BAN"], corpo,
                       larghezze=[3, 18, 16, 12, 3])
        testa = (f"<b>👤 Utenti normali</b> · {tot} · pagina {page + 1}/{pagine}\n"
                 f"Tocca il numero o il nome per aprire la chat.")
        testo = f"{testa}\n\n{tab}"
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
        con_url, senza_url, corpo = [], [], []
        for scarto, r in enumerate(righe, 1):
            n = inizio + scarto
            link = _link(r["user_id"], r["username"])
            azione = f"lb:unban:{r['user_id']}:{page}"
            corpo.append([str(n), _nome(r), _utente(r), str(r["user_id"]),
                          r["ban_reason"] or "—"])
            con_url.append([
                InlineKeyboardButton(text=_etichetta_btn(n, r), url=link),
                InlineKeyboardButton(text="♻️", callback_data=azione),
            ])
            senza_url.append([
                InlineKeyboardButton(text=_etichetta_btn(n, r), callback_data="a:noop"),
                InlineKeyboardButton(text="♻️", callback_data=azione),
            ])
        tab = _tabella(["#", "NOME", "USERNAME", "ID", "MOTIVO"], corpo,
                       larghezze=[3, 16, 14, 12, 20])
        testa = (f"<b>🚫 Utenti bannati</b> · {tot} · pagina {page + 1}/{pagine}\n"
                 f"Tocca il numero o il nome per aprire la chat.")
        testo = f"{testa}\n\n{tab}"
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
```
