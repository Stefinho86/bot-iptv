# handlers.py — verifica_cmd

```
@admin_router.message(Command("verifica"))
async def verifica_cmd(msg: Message, bot: Bot):
    await _ask_verify(msg, bot)

```
