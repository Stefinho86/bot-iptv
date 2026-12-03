# handlers.py — free_cmd

```
@admin_router.message(Command("liberi"))
async def free_cmd(msg: Message, state: FSMContext):
    await state.clear()
    rows = await db.free_lists()
    if not rows:
        return await msg.answer("Nessuna lista libera. Inseriscine una con /aggiungi.",
                                reply_markup=await kb.admin_menu())
    adesso = dt.datetime.now(dt.timezone.utc)
    righe = []
    for r in rows:
        scad = r.get("scadenza")
        righe.append([str(r["id"]), r["kind"], r["label"] or "-",
                      _ora(r["added_at"], "%d/%m %H:%M") if r.get("added_at") else "—",
                      _giorni_residui(scad)])
    tab = _tabella(["#", "TIPO", "ETICHETTA", "CARICATA", "SCAD."], righe,
                   larghezze=[4, 7, 26, 11, 13])
    valide = sum(1 for r in rows if not r.get("scadenza") or r["scadenza"] > adesso)
    testa = (f"<b>📋 Liste libere</b> · {len(rows)} totali · "
             f"{valide} valide · {len(rows) - valide} scadute")
    await msg.answer(f"{testa}\n\n{tab}", reply_markup=await kb.admin_menu())

```
