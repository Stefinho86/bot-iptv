# handlers.py — deverifica_cmd

```
@admin_router.message(Command("deverifica"))
async def deverifica_cmd(msg: Message):
    await db.clear_anon_verified(msg.chat.id)
    await msg.answer("Verifica revocata per questa chat.",
                     reply_markup=await kb.admin_menu())

```
