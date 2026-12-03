# handlers.py — orario_cmd

```
@admin_router.message(Command("orario"))
async def orario_cmd(msg: Message, state: FSMContext):
    await state.clear()
    await _mostra_fascia(msg, edit=False)

```
