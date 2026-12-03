# handlers.py — anon_cb

```
@anon_router.callback_query(AnonUnverified())
async def anon_cb(cb: CallbackQuery, bot: Bot):
    await cb.answer("Prima devi verificarti", show_alert=True)
    await _ask_verify(cb.message, bot, edit=True)

# ==================== UTENTE ====================
```
