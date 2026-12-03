# handlers.py — cb_reload

```
@admin_router.callback_query(F.data == "a:reload")
async def cb_reload(cb: CallbackQuery, bot: Bot):
    await cb.answer("Ricarico")
    from bot import avvisa_admin
    destinatario = None if cb.from_user.id == kb.ANON_ID else cb.from_user.id
    await avvisa_admin(bot, solo=destinatario)
    await _edit(cb.message, "Bot ricaricato.\n\nPannello:", await kb.admin_menu())

```
