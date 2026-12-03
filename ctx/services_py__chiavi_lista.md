# services.py — chiavi_lista

```
def chiavi_lista(kind, p):
    out = set()
    if kind == "xtream":
        h = _host_norm(p.get("server"))
        u = (p.get("username") or "").strip().lower()
        w = (p.get("password") or "").strip().lower()
        if h and u:
            out.add(f"xt|{h}|{u}")
        if u and w:
            out.add(f"xp|{u}|{w}")
    elif kind == "stalker":
        h = _host_norm(p.get("portal"))
        m = (p.get("mac") or "").replace("-", ":").upper()
        if h and m:
            out.add(f"sp|{h}|{m}")
        elif m:
            out.add(f"sm|{m}")
    else:
        u = _url_norm(p.get("url"))
        if u.strip("|"):
            out.add("m3u|" + u)
    return out


```
