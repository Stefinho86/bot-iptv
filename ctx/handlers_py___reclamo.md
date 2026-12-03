# handlers.py — _reclamo

```
async def _reclamo(msg, bot):
    testo = _fmt(await db.get_setting("ph_reclamo"),
                 name=_esc(msg.from_user.first_name or "bello"),
                 bot=await _bot_tag(bot))
    try:
        await msg.reply(testo, reply_markup=_kbd_privato(await bot.me()),
                        link_preview_options=NO_PREVIEW)
    except Exception:
        pass

# ==================== PAGINE ====================
```
