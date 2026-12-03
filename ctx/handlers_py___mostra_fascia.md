# handlers.py — _mostra_fascia

```
async def _mostra_fascia(target, edit):
    testo = await _fascia_testo()
    kbd = await _fascia_kbd()
    if edit:
        await _edit(target, testo, kbd)
    else:
        await target.answer(testo, reply_markup=kbd)

```
