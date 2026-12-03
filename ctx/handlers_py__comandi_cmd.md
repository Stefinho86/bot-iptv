# handlers.py — comandi_cmd

```
@admin_router.message(Command("comandi"))
async def comandi_cmd(msg: Message, state: FSMContext):
    await state.clear()
    await msg.answer(_comandi_text(), reply_markup=kb.nav("a:menu"))

```
