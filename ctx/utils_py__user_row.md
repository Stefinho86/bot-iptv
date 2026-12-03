# utils.py — user_row

```
def user_row(uid, banned):
    return [B(text=("✅ Sblocca" if banned else "🚫 Banna"),
              callback_data=f"u:{'unban' if banned else 'ban'}:{uid}")]


```
