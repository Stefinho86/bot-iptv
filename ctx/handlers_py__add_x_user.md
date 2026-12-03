# handlers.py — add_x_user

```
@admin_router.message(Add.x_user, F.text)
async def add_x_user(msg: Message, state: FSMContext):
    u = (msg.text or "").strip()
    if not u or " " in u:
        return await msg.answer("Utente non valido: niente spazi.",
                                reply_markup=kb.nav("a:b:xserver"))
    await state.update_data(username=u)
    await state.set_state(Add.x_pass)
    await msg.answer("Ora la password.", reply_markup=kb.nav("a:b:xuser"))

```
