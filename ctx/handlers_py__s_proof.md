# handlers.py — s_proof

```
@admin_router.callback_query(F.data == "s:proof")
async def s_proof(cb: CallbackQuery):
    await cb.answer("Foto di prova")
    cur = await db.get_int("send_proof")
    await db.set_setting("send_proof", "0" if cur else "1")
    await cb.message.edit_reply_markup(reply_markup=await _settings_kb())

```
