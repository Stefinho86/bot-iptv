# utils.py — force

```
def force(cid, back="a:add"):
    return K(inline_keyboard=[
        [B(text="✅ INSERISCI UGUALMENTE", callback_data=f"a:force:{cid}")],
        [B(text="⬅️ Indietro", callback_data=back)],
        [B(text="🏠 Menu", callback_data="a:menu")],
        [B(text="❌ Annulla", callback_data="a:cancel")],
    ])


```
