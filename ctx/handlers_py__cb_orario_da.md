# handlers.py — cb_orario_da

```
@admin_router.callback_query(F.data == "o:da")
async def cb_orario_da(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    _acceso, da, _a = await orario.impostazioni()
    await state.set_state(SetTxt.sil_da)
    await _edit(cb.message, f"Inizio della fascia. Attuale: <b>{da}</b>\n\n"
                            f"Mandami l'ora nel formato <code>00:00</code> (ora di Roma)." + HINT,
                kb.nav("a:orario"))

```
