# handlers.py — set_joke_api

```
@admin_router.message(SetTxt.joke_api)
async def set_joke_api(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if t and t != "-" and not t.startswith("http"):
        return await msg.answer("Serve un indirizzo che inizi con http, oppure <code>-</code>.",
                                reply_markup=kb.nav("a:joke"))
    await db.set_setting("joke_api", "" if t == "-" else t)
    await state.clear()
    await msg.answer("Servizio aggiornato." if t != "-" else "Uso solo la riserva interna.",
                     reply_markup=await _joke_kb())

# ==================== COMANDI ELENCO ====================
```
