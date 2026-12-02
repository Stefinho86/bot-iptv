# handlers.py — parte 16/56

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
```
