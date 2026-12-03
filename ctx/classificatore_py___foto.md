# classificatore.py — _foto

```
def _foto(msg):
    if msg.photo:
        return True
    doc = getattr(msg, "document", None)
    if doc and (doc.mime_type or "").startswith(FOTO_MIME):
        return True
    return False


```
