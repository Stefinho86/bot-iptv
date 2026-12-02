# services.py — parte 10/10

```
            server = f"{scheme}{host}" + (f":{port}" if port else "")
            if "@" in netloc:
                alts.append(f"{scheme}{netloc.split('@', 1)[1]}")
        else:
            server = _base(raw)
        add({"kind": "xtream", "label": f"{server} · {user}",
             "payload": {"server": server, "username": user,
                         "password": pwd, "alts": alts}})

    for m in URL.finditer(text):
        u = m.group(0).rstrip(".,;)")
        low = u.lower()
        if "get.php" in low:
            continue
        if M3U_EXT.search(low):
            add({"kind": "m3u", "label": _base(u), "payload": {"url": u}})
        elif "/c/" in low or "portal.php" in low:
            it = {"kind": "stalker", "label": _base(u),
                  "payload": {"portal": _base(u), "mac": ""}}
            it["_pos"] = m.start()
            add(it)

    mac_pos = [(m.start(), m.group(0).upper()) for m in MAC.finditer(text)]
    usati = set()
    for it in items:
        if it["kind"] != "stalker" or it["payload"].get("mac"):
            it.pop("_pos", None)
            continue
        pos = it.pop("_pos", None)
        if pos is None:
            continue
        candidati = [(abs(pos - mp), i, mm) for i, (mp, mm) in enumerate(mac_pos)
                     if i not in usati]
        if candidati:
            _, i, mm = min(candidati)
            usati.add(i)
            it["payload"]["mac"] = mm

    senza_mac = [i for i in items if i["kind"] == "stalker" and not i["payload"]["mac"]]
    if senza_mac:
        print(f"detect_many: {len(senza_mac)} portali scartati, MAC non trovato")
    return [i for i in items if i["kind"] != "stalker" or i["payload"]["mac"]]
```
