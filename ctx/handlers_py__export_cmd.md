# handlers.py — export_cmd

```
@admin_router.message(Command("esporta"))
async def export_cmd(msg: Message, state: FSMContext):
    await state.clear()
    data = await db.all_free_payloads()
    if not data:
        return await msg.answer("Nessuna lista libera da esportare.",
                                reply_markup=await kb.admin_menu())
    path = Path("/tmp/export.json")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    await msg.answer_document(FSInputFile(path), reply_markup=await kb.admin_menu())

```
