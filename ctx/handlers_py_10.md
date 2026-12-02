# handlers.py — parte 10/58

```
            f"🌙 {fascia} · ora Roma {ora} · "
            f"{'DENTRO la fascia' if in_fascia else 'fuori fascia'}\n"
            f"🔕 Silenzio totale: {'ON' if totale else 'OFF'}\n"
            f"Tu: {tu}\n"
            f"Ora server: {_ora(dt.datetime.now(dt.timezone.utc))} (Europe/Rome)")

def _blocchi(testo):
    fuori, corrente = [], []
    for riga in (testo or "").splitlines():
        if riga.strip():
            corrente.append(riga.strip())
        elif corrente:
            fuori.append(corrente)
            corrente = []
    if corrente:
        fuori.append(corrente)
    return fuori

def _parse_m3u(testo):
    out = []
    for riga in (testo or "").splitlines():
        r = riga.strip()
        if r.startswith("http"):
            out.append({"kind": "m3u", "label": r[:40], "payload": {"url": r}})
    return out

def _parse_xtream(testo):
    out = []
    for b in _blocchi(testo):
        if len(b) < 3:
            continue
        server = b[0]
        if not server.startswith("http"):
            server = "http://" + server
        if not re.match(r"^https?://[^\s/]+", server):
            continue
        out.append({"kind": "xtream", "label": server.rstrip("/"),
                    "payload": {"server": server.rstrip("/"),
                                "username": b[1], "password": b[2]}})
    return out

def _parse_stalker(testo):
    out = []
    for b in _blocchi(testo):
        if len(b) < 2:
            continue
        portal = b[0]
        if not portal.startswith("http"):
            portal = "http://" + portal
        if not re.match(r"^https?://[^\s/]+", portal):
            continue
        mac = b[1].upper().replace("-", ":")
        if not MAC_RE.match(mac):
            continue
        out.append({"kind": "stalker", "label": portal.rstrip("/"),
                    "payload": {"portal": portal.rstrip("/"), "mac": mac}})
    return out

def _pulisci(uid):
    for cid, d in list(MULTI.items()):
```
