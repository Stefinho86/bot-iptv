# handlers.py — _kbd_privato

```
def _kbd_privato(me):
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✍️ Scrivimi in privato",
                             url=f"https://t.me/{me.username}")]])

```
