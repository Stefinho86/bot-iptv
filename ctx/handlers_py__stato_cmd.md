# handlers.py — stato_cmd

```
@admin_router.message(Command("stato"))
async def stato_cmd(msg: Message, bot: Bot, state: FSMContext):
    await state.clear()
    await msg.answer(await _stato_text(msg, bot),
                     reply_markup=await kb.admin_menu())

```
