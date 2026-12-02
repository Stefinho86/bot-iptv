# handlers.py — parte 14/58

```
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
```
