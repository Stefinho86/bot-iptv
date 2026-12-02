# handlers.py — parte 41/58

```
@admin_router.callback_query(F.data.startswith("a:ok:"))
async def add_confirm(cb: CallbackQuery, state: FSMContext):
    cid = cb.data.split(":")[2]
    item = TMP.get(cid)
    if not item:
        await state.clear()
        return await cb.answer("Anteprima scaduta, rifai l'inserimento", show_alert=True)
    await cb.answer()
    await _edit(cb.message, "Sto testando la lista, attendi...")
    res = await test_list(item["kind"], item["payload"])
    if res.frame:
        res.frame.unlink(missing_ok=True)
    if res.ok:
        TMP.pop(cid, None)
        await state.clear()
        lid = await db.add_list(item["kind"], item["payload"],
                                item.get("label") or "-", cb.from_user.id)
        await db.set_test(lid, True, res.note)
        await db.log(cb.from_user.id, "add", f"{lid} {item['kind']}")
        return await _edit(cb.message,
                           f"Salvata-lista #{lid} ({item['kind']}).\nTest superato.",
                           await kb.admin_menu())
    # test fallito: si resta in Add.confirm, così puoi rimandare la lista o forzare
    await state.update_data(kind=item["kind"])
    await state.set_state(Add.confirm)
    await _edit(cb.message,
                f"Test <b>non superato</b>: {res.note}\n\n{preview(item)}\n\n"
                f"Vuoi inserirla ugualmente?",
                kb.force(cid, f"a:b:{item['kind']}"))

@admin_router.callback_query(F.data.startswith("a:force:"))
async def add_force(cb: CallbackQuery, state: FSMContext):
    cid = cb.data.split(":")[2]
    item = TMP.pop(cid, None)
    if not item:
        await state.clear()
        return await cb.answer("Anteprima scaduta", show_alert=True)
    await cb.answer()
    await state.clear()
    lid = await db.add_list(item["kind"], item["payload"],
                            item.get("label") or "-", cb.from_user.id)
    await db.set_test(lid, False, "inserita senza test superato")
    await db.log(cb.from_user.id, "add", f"{lid} {item['kind']} forzata")
    await _edit(cb.message,
                f"Salvata ugualmente-lista #{lid} ({item['kind']}).",
                await kb.admin_menu())

# ---- import massivo da txt ----
def _bulk_line(n, it):
    p = it["payload"]
    if it["kind"] == "xtream":
        return (f"{n}. <b>XT</b>\n"
                f"user: <code>{p['username']}</code>\n"
                f"pass: <code>{p['password']}</code>\n"
                f"<code>{p['server']}</code>")
    if it["kind"] == "stalker":
        return f"{n}. <b>ST</b> <code>{p['mac']}</code> · <code>{p['portal']}</code>"
    return f"{n}. <b>M3U</b>\n<code>{p['url']}</code>"

BULK_PER_PAGE = 10
```
