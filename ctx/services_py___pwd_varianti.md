# services.py — _pwd_varianti

```
def _pwd_varianti(pwd):
    v = [pwd]
    for a, b in (("0", "o"), ("o", "0"), ("1", "l"), ("l", "1")):
        x = pwd.replace(a, b)
        if x != pwd and x not in v:
            v.append(x)
    for x in list(v):
        if x.endswith(".") and (x[:-1] + "0") not in v:
            v.append(x[:-1] + "0")
        if x.endswith("0") and (x[:-1] + ".") not in v:
            v.append(x[:-1] + ".")
    return v[:4]


```
