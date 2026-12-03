# handlers.py — cb_lista_ban

```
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
```
