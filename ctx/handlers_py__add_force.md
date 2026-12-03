# handlers.py — add_force

```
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
```
