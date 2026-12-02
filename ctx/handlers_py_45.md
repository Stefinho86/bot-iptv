# handlers.py — parte 45/58

```
        try:
            await msg.answer(fine, reply_markup=await kb.admin_menu())
        except Exception:
            pass

@admin_router.callback_query(F.data.startswith("a:bok:"))
async def bulk_confirm(cb: CallbackQuery, state: FSMContext):
    cid = cb.data.split(":")[2]
    d = BULK.pop(cid, None)
    await state.clear()
    if not d:
        return await cb.answer("Riepilogo scaduto", show_alert=True)
    scelte = [d["items"][i] for i in sorted(d["sel"])]
    if not scelte:
        BULK[cid] = d
        return await cb.answer("Non hai selezionato nessuna lista", show_alert=True)
    await cb.answer()
    await _edit(cb.message, f"Salvo {len(scelte)} liste...")
    ids = []
    for it in scelte:
        lid = await db.add_list(it["kind"], it["payload"],
                                it.get("label") or "-", cb.from_user.id)
        ids.append(lid)
    await db.log(cb.from_user.id, "bulk_add", str(len(ids)))
    await _edit(cb.message, f"Salvate {len(ids)} liste. Test in corso...")
    asyncio.create_task(_bulk_test(cb.message, ids))

@admin_router.message(Command("annulla"))
async def cancel_cmd(msg: Message, state: FSMContext):
    _pulisci(msg.from_user.id)
    await state.clear()
    await msg.answer("Operazione annullata.", reply_markup=await kb.admin_menu())


# ==================== LISTE E STORICO ====================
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

@admin_router.callback_query(F.data == "a:free")
async def cb_free(cb: CallbackQuery):
    await cb.answer()
    await _edit(cb.message, "Quali liste libere vuoi vedere?", kb.free_kinds())
```
