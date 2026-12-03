# handlers.py — _num

```
def _num(data, idx):
    try:
        return int((data or "").split(":")[idx])
    except Exception:
        return 0

```
