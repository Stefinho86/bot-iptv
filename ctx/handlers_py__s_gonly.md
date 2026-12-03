# handlers.py — s_gonly

```
@admin_router.callback_query(F.data == "s:gonly")
async def s_gonly(cb: CallbackQuery):
    await cb.answer("Filtro gruppo")
    cur = await db.get_int("group_only")
    await db.set_setting("group_only", "0" if cur else "1")
    await cb.message.edit_reply_markup(reply_markup=await _settings_kb())

```
