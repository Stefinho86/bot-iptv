# handlers.py — _bulk_test

```
async def _bulk_test(msg, ids):
    ok = ko = 0
    for n, lid in enumerate(ids, 1):
        row = await db.get_list(lid)
        p = await db.payload_of(row)
        res = await test_list(row["kind"], p)
        await db.set_test(lid, res.ok, res.note)
        if res.ok:
            ok += 1
            await db.set_payload(lid, p)
        else:
            ko += 1
        if n % 10 == 0:
            try:
                await msg.edit_text(f"Test {n}/{len(ids)} — superati {ok}, falliti {ko}")
            except Exception:
                pass
    fine = (f"Test finito: {ok} superati, {ko} non superati su {len(ids)}.\n"
            f"Restano tutte in uso.")
    try:
        await msg.edit_text(fine, reply_markup=await kb.admin_menu())
    except Exception:
        try:
            await msg.answer(fine, reply_markup=await kb.admin_menu())
        except Exception:
            pass

```
