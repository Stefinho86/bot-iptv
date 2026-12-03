# handlers.py — freeform

```
@admin_router.message(StateFilter(None), F.chat.type == "private",
async def freeform(msg: Message, state: FSMContext):
    text = msg.text or msg.caption or ""
    item = detect(text)
    if item:
        await _ask_confirm(msg, state, item)

# ==================== RISPOSTE AI PROMPT ====================
```
