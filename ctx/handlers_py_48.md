# handlers.py — parte 48/56

```
    filtro, pagina = "all", 0
    if len(pezzi) > 2:
        if pezzi[2] in FILTRI_NOMI:
            filtro = pezzi[2]
            if len(pezzi) > 3 and pezzi[3].isdigit():
                pagina = int(pezzi[3])
        elif pezzi[2].isdigit():
            pagina = int(pezzi[2])
    await cb.answer()
    await _hist(cb.message, filtro, pagina, edit=True)


@admin_router.callback_query(F.data.startswith("a:rev:"))
async def revoke_cb(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    aid, filtro, page = None, "all", 0
    if len(pezzi) > 2 and pezzi[2].isdigit():
        aid = int(pezzi[2])
    if len(pezzi) > 3 and pezzi[3] in FILTRI_NOMI:
        filtro = pezzi[3]
    if len(pezzi) > 4 and pezzi[4].isdigit():
        page = int(pezzi[4])
    row = await db.revoke(aid) if aid else None
    await cb.answer("Revocata" if row else "Non trovata")
    if row:
        await db.log(cb.from_user.id, "revoca", str(row["id"]))
    await _hist(cb.message, filtro, page, edit=True)


@admin_router.message(Command("revoca"))
async def revoca_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        row = await db.revoke(int(p[1])) if p[1].isdigit() else None
        return await msg.answer("Revocata." if row else "ID assegnazione non valido.",
                                reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="revoca")
    await msg.answer("Quale assegnazione vuoi revocare? Mandami il numero "
                     "(lo trovi con /assegnazioni)." + HINT,
                     reply_markup=kb.nav("a:hist:all:0"))

# ==================== UTENTI ====================
@admin_router.message(Command("utenti"))
async def users_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        return await _show_users(msg, p[1])
    await state.set_state(Ask.wait)
    await state.update_data(action="utenti")
    await msg.answer("Chi vuoi cercare? Mandami ID o @username." + HINT,
                     reply_markup=kb.nav("a:menu"))

async def _show_users(msg, q):
    rows = await db.find_users(q)
    if not rows:
        return await msg.answer("Nessun utente trovato.",
                                reply_markup=kb.nav("a:menu"))
```
