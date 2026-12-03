# handlers.py — _pun_kb

```
async def _pun_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Cambia punizione", callback_data="pun:azione")],
        [InlineKeyboardButton(text="✏️ Messaggio nel gruppo", callback_data="pun:gruppo")],
        [InlineKeyboardButton(text="✏️ Messaggio agli admin", callback_data="pun:admin")],
        [InlineKeyboardButton(text="🧪 Prova messaggio admin", callback_data="pun:prova")],
        [InlineKeyboardButton(text="♻️ Ripristina predefiniti", callback_data="pun:reset")],
        [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:set")],
        [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
    ])

```
