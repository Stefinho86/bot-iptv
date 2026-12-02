# handlers.py — parte 58/58

```

    await state.clear()
    await msg.answer(testo, reply_markup=await kb.admin_menu())

# ==================== PARACADUTE ====================
@admin_router.callback_query(F.data.startswith("a:"))
async def cb_fallback_a(cb: CallbackQuery):
    await cb.answer("Azione non disponibile, riapri il pannello con /admin")

@admin_router.callback_query(F.data.startswith("s:"))
async def cb_fallback_s(cb: CallbackQuery):
    await cb.answer("Azione non disponibile, riapri le impostazioni con /admin")

@admin_router.callback_query(F.data.startswith("o:"))
async def cb_fallback_o(cb: CallbackQuery):
    await cb.answer("Voce non disponibile, riapri con /orario")
```
