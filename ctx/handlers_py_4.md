# handlers.py — parte 4/58

```
    d, s = divmod(s, 86400)
    h, s = divmod(s, 3600)
    m = s // 60
    out = []
    if d:
        out.append(f"{d}g")
    if h:
        out.append(f"{h}h")
    if m and not d:
        out.append(f"{m}m")
    return " ".join(out) or "pochi minuti"


def _tabella(intestazioni, righe, larghezze=None, coda=None):
    """Tabella monospace: dentro <pre> gli spazi tengono le colonne dritte."""
    teste = [_esc(str(h)) for h in intestazioni]
    celle = [[_esc(str(c)) for c in r] for r in righe]

    def misura(v):
        return len(v)

    if larghezze is None:
        larghezze = [max([misura(teste[i])] + [misura(r[i]) for r in celle])
                     for i in range(len(teste))]

    def taglia(v, w):
        if len(v) <= w:
            return v
        t = v[:max(1, w - 1)]
        if t.count("&") > t.count(";"):
            t = t[:t.rfind("&")]
        return t + "…"

    def componi(vals):
        return "  ".join(
            taglia(v, larghezze[i]).ljust(larghezze[i]) for i, v in enumerate(vals)).rstrip()

    out = [componi(teste), "━" * (sum(larghezze) + 2 * (len(larghezze) - 1))]
    for r in celle:
        out.append(componi(r))
    if coda:
        out.append(coda)
    return "<pre>" + "\n".join(out) + "</pre>"


def _giorni_residui(scadenza):
    if not scadenza:
        return "—"
    delta = (scadenza - dt.datetime.now(dt.timezone.utc)).days
    if delta < 0:
        return f"scaduta da {-delta}g"
    if delta == 0:
        return "oggi"
    return f"{delta}g"

async def _silenzio_totale():
    """Silenzio totale: solo gli admin passano, nessuna lista, nessuna risposta."""
    return await db.get_int("sil_totale") == 1

async def _quadro(s):
```
