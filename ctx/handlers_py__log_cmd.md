# handlers.py — log_cmd

```
@admin_router.message(Command("log"))
async def log_cmd(msg: Message):
    await _manda_log(msg)

```
