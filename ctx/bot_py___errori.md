# bot.py — _errori

```
async def _errori(event: ErrorEvent):
    """aiogram 3 passa un ErrorEvent: dentro ci sono .update e .exception."""
    exception = getattr(event, "exception", None)
    update = getattr(event, "update", None)
    if exception is None:
        return True
    print(f"ERRORE HANDLER: {type(exception).__name__}: {exception}")
    traceback.print_exception(type(exception), exception, exception.__traceback__)
    testo = f"{type(exception).__name__}: {exception}"[:190]
    try:
        cb = getattr(update, "callback_query", None) if update else None
        if cb:
            await cb.answer(f"ERRORE {testo}", show_alert=True)
            return True
        msg = getattr(update, "message", None) if update else None
        if msg:
            await msg.answer(f"<b>ERRORE</b>\n<code>{testo}</code>")
    except Exception:
        pass
    return True


```
