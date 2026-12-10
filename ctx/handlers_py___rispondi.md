# handlers.py — _rispondi

```
async def _rispondi(msg, testo, kbd=None, foto=None, uid=None):
    """Nel gruppo, in fascia, il messaggio va in privato: così non lo cancellano."""
    dest = uid or (msg.from_user.id if msg.from_user else None)
    if await orario.in_finestra() and msg.chat.type != "private" and dest:
        try:
            if foto:
                await msg.bot.send_photo(dest, FSInputFile(foto), caption=testo,
                                         reply_markup=kbd, link_preview_options=NO_PREVIEW)
            else:
                await msg.bot.send_message(dest, testo, reply_markup=kbd,
                                           link_preview_options=NO_PREVIEW)
            return
        except Exception:
            pass
    if foto:
        await msg.answer_photo(FSInputFile(foto), caption=testo, reply_markup=kbd,
                               link_preview_options=NO_PREVIEW)
    else:
        await msg.answer(testo, reply_markup=kbd, link_preview_options=NO_PREVIEW)
```
