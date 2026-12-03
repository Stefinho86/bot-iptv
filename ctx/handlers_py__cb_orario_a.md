# handlers.py — cb_orario_a

```
@admin_router.callback_query(F.data == "o:a")
async def cb_orario_a(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    _acceso, _da, a = await orario.impostazioni()
    await state.set_state(SetTxt.sil_a)
    await _edit(cb.message, f"Fine della fascia. Attuale: <b>{a}</b>\n\n"
                            f"Mandami l'ora nel formato <code>07:00</code> (ora di Roma)." + HINT,
                kb.nav("a:orario"))

```
