# handlers.py — cb_orario_totale

```
@admin_router.callback_query(F.data == "o:totale")
async def cb_orario_totale(cb: CallbackQuery):
    cur = await db.get_int("sil_totale")
    await db.set_setting("sil_totale", "0" if cur else "1")
    await db.log(cb.from_user.id, "silenzio",
                 "totale spento" if cur else "totale attivato")
    await cb.answer("Silenzio totale spento" if cur else "Silenzio totale attivato")
    await _mostra_fascia(cb.message, edit=True)

```
