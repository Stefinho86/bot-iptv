# handlers.py — _mostra_bannati

```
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

```
