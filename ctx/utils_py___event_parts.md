# utils.py — _event_parts

```
def _event_parts(event):
    msg = event if isinstance(event, Message) else getattr(event, "message", None)
    user = getattr(event, "from_user", None)
    sc = getattr(msg, "sender_chat", None) if msg else None
    chat = getattr(msg, "chat", None) if msg else None
    return user, sc, chat


```
