# utils.py — pop_token

```
def pop_token(t):
    item = _TOKENS.pop(t, None)
    if not item:
        return None
    chat_id, exp = item
    return chat_id if exp > time.time() else None


```
