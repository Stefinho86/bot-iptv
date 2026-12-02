# handlers.py — parte 6/23

```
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
```
