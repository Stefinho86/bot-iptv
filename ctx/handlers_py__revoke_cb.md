# handlers.py — revoke_cb

```
@admin_router.callback_query(F.data.startswith("a:rev:"))
async def revoke_cb(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    aid, filtro, page = None, "all", 0
    if len(pezzi) > 2 and pezzi[2].isdigit():
        aid = int(pezzi[2])
    if len(pezzi) > 3 and pezzi[3] in FILTRI_NOMI:
        filtro = pezzi[3]
    if len(pezzi) > 4 and pezzi[4].isdigit():
        page = int(pezzi[4])
    row = await db.revoke(aid) if aid else None
    await cb.answer("Revocata" if row else "Non trovata")
    if row:
        await db.log(cb.from_user.id, "revoca", str(row["id"]))
    await _hist(cb.message, filtro, page, edit=True)


```
