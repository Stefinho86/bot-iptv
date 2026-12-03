# handlers.py — cb_toggle

```
@admin_router.callback_query(F.data == "a:toggle")
async def cb_toggle(cb: CallbackQuery):
    cur = await db.get_int("enabled")
    await db.set_setting("enabled", "0" if cur else "1")
    await cb.answer("Bot spento" if cur else "Bot attivo")
    await _edit(cb.message, await _quadro(await db.stats()), await kb.admin_menu())

# ==================== FASCIA SILENZIO ====================
```
