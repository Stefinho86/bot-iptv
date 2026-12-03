# handlers.py — silenzio_cmd

```
@admin_router.message(Command("silenzio"))
async def silenzio_cmd(msg: Message, state: FSMContext):
    await state.clear()
    cur = await db.get_int("sil_totale")
    await db.set_setting("sil_totale", "0" if cur else "1")
    await db.log(msg.from_user.id, "silenzio",
                 "totale spento" if cur else "totale attivato")
    await msg.answer("🔔 Silenzio totale tolto: il bot risponde di nuovo a tutti."
                     if cur else
                     "🔕 Silenzio totale attivo: solo gli admin passano, "
                     "nessuna lista e nessuna risposta agli utenti.",
                     reply_markup=await kb.admin_menu())

```
