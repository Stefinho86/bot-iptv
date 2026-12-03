# utils.py — confirm

```
def confirm(cid, back="a:add"):
    return K(inline_keyboard=[
        [B(text="🧪 TESTA E SALVA", callback_data=f"a:ok:{cid}")],
        [B(text="⬅️ Indietro", callback_data=back)],
        [B(text="🏠 Menu", callback_data="a:menu")],
        [B(text="❌ Annulla", callback_data="a:cancel")],
    ])


```
