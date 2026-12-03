# handlers.py — cb_verify

```
@admin_router.callback_query(F.data == "a:verify")
async def cb_verify(cb: CallbackQuery, bot: Bot):
    await cb.answer()
    await _ask_verify(cb.message, bot, edit=True)

```
