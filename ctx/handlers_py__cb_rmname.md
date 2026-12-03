# handlers.py — cb_rmname

```
@admin_router.callback_query(F.data.startswith("a:rmname:"))
async def cb_rmname(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":", 2)
    if len(pezzi) < 3 or not pezzi[2]:
        return await cb.answer("Pulsante non valido", show_alert=True)
    nome = pezzi[2]
    await cb.answer("Rimosso")
    await db.del_admin_name(nome)
    await db.log(cb.from_user.id, "admin_del_name", nome)
    await _show_admins(cb)

# ==================== IMPOSTAZIONI ====================
```
