# handlers.py — cb_orario_toggle

```
@admin_router.callback_query(F.data == "o:toggle")
async def cb_orario_toggle(cb: CallbackQuery):
    cur = await db.get_int("silenzio_on")
    await db.set_setting("silenzio_on", "0" if cur else "1")
    await db.log(cb.from_user.id, "silenzio", "spenta" if cur else "attivata")
    await cb.answer("Fascia spenta" if cur else "Fascia attivata")
    await _mostra_fascia(cb.message, edit=True)

```
