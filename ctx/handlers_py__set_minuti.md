# handlers.py — set_minuti

```
@admin_router.message(SetTxt.minuti)
async def set_minuti(msg: Message, state: FSMContext):
    n = (msg.text or "").strip()
    if not n.isdigit() or int(n) < 1:
        return await msg.answer("Serve un numero di minuti maggiore di zero.",
                                reply_markup=kb.nav("a:frasi"))
    await db.set_setting("thanks_min", n)
    await state.clear()
    await msg.answer(f"Tempo di ringraziamento impostato a {n} minuti.",
                     reply_markup=await _frasi_kb())

# ==================== PUNIZIONE MANCATO RINGRAZIAMENTO ====================
PUN_HINT = ("\n\nSegnaposto: <code>{user}</code> menzione dell'utente, <code>{name}</code> "
            "nome, <code>{id}</code> ID, <code>{minuti}</code> minuti, "
            "<code>{punizione}</code> punizione, <code>{lista}</code> numero lista, "
            "<code>{quando}</code> data e ora.")

```
