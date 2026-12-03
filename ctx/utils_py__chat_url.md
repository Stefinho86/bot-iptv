# utils.py — chat_url

```
def chat_url(uid, username=None):
    n = re.sub(r"[^A-Za-z0-9_]", "", username or "")[:32]
    if n:
        return f"https://t.me/{n}"
    return f"tg://user?id={uid}"


```
