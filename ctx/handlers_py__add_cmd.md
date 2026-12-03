# handlers.py — add_cmd

```
@admin_router.message(Command("aggiungi"))
async def add_cmd(msg: Message, state: FSMContext):
    await state.clear()
    await msg.answer("Che tipo di lista vuoi inserire?", reply_markup=kb.kinds())

```
