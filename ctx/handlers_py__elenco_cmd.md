# handlers.py — elenco_cmd

```
@admin_router.message(Command("elenco"))
async def elenco_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    pagina = int(p[1]) - 1 if len(p) > 1 and p[1].strip().isdigit() else 0
    await _mostra_utenti(msg, max(0, pagina), edit=False)

```
