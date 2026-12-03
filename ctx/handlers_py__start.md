# handlers.py — start

```
@user_router.message(Command("start"))
async def start(msg: Message, bot: Bot):
    await db.touch_user(msg.from_user.id, msg.from_user.username, msg.from_user.full_name)
    if await kb.is_admin_event(msg):
        return await msg.answer(await _quadro(await db.stats()),
                                reply_markup=await kb.admin_menu())
    if not await kb.member_ok(bot, msg.from_user.id):
        return await msg.answer(await kb.not_member_text(),
                                reply_markup=await kb.join_kb())
    await _welcome(msg)

```
