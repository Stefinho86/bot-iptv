# handlers.py — _bot_tag

```
async def _bot_tag(bot):
    try:
        return "@" + (await bot.me()).username
    except Exception:
        return "@bot"

```
