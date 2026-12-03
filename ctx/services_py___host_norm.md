# services.py — _host_norm

```
def _host_norm(valore):
    s = (valore or "").strip().lower()
    s = re.sub(r"^[a-z]+://", "", s)
    s = s.split("/")[0]
    if "@" in s:
        s = s.split("@", 1)[1]
    s = s.split(":")[0]
    return s.strip(".")


```
