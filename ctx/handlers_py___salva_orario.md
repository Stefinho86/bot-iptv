# handlers.py — _salva_orario

```
async def _salva_orario(msg, state, chiave):
    valore = orario.normalizza(msg.text or "")
    if not valore:
        return await msg.answer("Orario non valido. Formato: 00:00",
                                reply_markup=kb.nav("a:orario"))
    await db.set_setting(chiave, valore)
    await state.clear()
    acceso, da, a = await orario.impostazioni()
    avviso = orario._valida(da, a)
    testo = await _fascia_testo()
    if avviso:
        testo = f"⚠️ {avviso}\n\n{testo}"
    await msg.answer(testo, reply_markup=await _fascia_kbd())

```
