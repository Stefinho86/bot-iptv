# handlers.py — cb_exp

```
@admin_router.callback_query(F.data == "a:exp")
async def cb_exp(cb: CallbackQuery):
    data = await db.all_free_payloads()
    if not data:
        return await cb.answer("Nessuna lista libera", show_alert=True)
    await cb.answer()
    path = Path("/tmp/export.json")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    await cb.message.answer_document(FSInputFile(path))

# ==================== INSERIMENTO LIBERO ====================
                      NotCommand(), F.text | F.photo)
```
