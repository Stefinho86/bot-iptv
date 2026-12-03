# handlers.py — set_pun_admin

```
@admin_router.message(SetTxt.pun_admin)
async def set_pun_admin(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:pun"))
    await db.set_setting("pun_admin", msg.html_text)
    await state.clear()
    await msg.answer("Messaggio per gli admin aggiornato.", reply_markup=await _pun_kb())

# ==================== BARZELLETTE (impostazioni) ====================
```
