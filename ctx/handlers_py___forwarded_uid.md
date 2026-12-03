# handlers.py — _forwarded_uid

```
def _forwarded_uid(msg):
    fo = getattr(msg, "forward_origin", None)
    if fo is not None:
        mittente = getattr(fo, "sender_user", None)
        if mittente:
            return mittente.id
        chat = getattr(fo, "sender_chat", None)
        if chat:
            return chat.id
        return None
    vecchio = getattr(msg, "forward_from", None)
    return vecchio.id if vecchio else None

```
