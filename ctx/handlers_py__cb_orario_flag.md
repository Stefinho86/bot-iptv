# handlers.py — cb_orario_flag

```
@admin_router.callback_query(F.data.startswith("o:f:"))
async def cb_orario_flag(cb: CallbackQuery):
    chiave = (cb.data or "").split(":", 2)[2]
    if chiave not in orario.CHIAVI:
        return await cb.answer("Voce sconosciuta", show_alert=True)
    cur = await db.get_int(chiave)
    await db.set_setting(chiave, "0" if cur else "1")
    await db.log(cb.from_user.id, "silenzio",
                 f"{chiave} {'spento' if cur else 'acceso'}")
    await cb.answer("Spento" if cur else "Acceso")
    await _mostra_fascia(cb.message, edit=True)

```
