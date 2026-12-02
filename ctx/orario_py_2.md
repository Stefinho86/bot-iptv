# orario.py — parte 2/3

```

def _in_finestra(quando, da, a):
    d, f = _minuti(da), _minuti(a)
    if d is None or f is None:
        return False
    locale = quando.astimezone(ROMA)
    m = locale.hour * 60 + locale.minute
    if d == f:
        return True
    if d < f:
        return d <= m < f
    return m >= d or m < f


async def attiva(quando=None):
    acceso, da, a = await impostazioni()
    if not acceso:
        return False
    if _valida(da, a):
        return False
    return _in_finestra(quando or dt.datetime.now(dt.timezone.utc), da, a)


async def consenti(chiave):
    """True se l'azione è ammessa in questo momento."""
    if not await attiva():
        return True
    return await db.get_int(chiave) == 1


def stato_breve(acceso, da, a):
    return f"ATTIVA {da}→{a}" if acceso else "SPENTA"


def _stato_esteso(acceso, da, a, adesso):
    if not acceso:
        return "⚪ Spenta — il bot risponde a qualsiasi ora."
    if _in_finestra(adesso, da, a):
        return f"🔴 IN CORSO ADESSO, fino alle {a}."
    return f"🟢 Impostata {da}–{a}, fuori orario."


async def kb():
    acceso, da, a = await impostazioni()
    adesso = dt.datetime.now(dt.timezone.utc)
    if not acceso:
        etichetta = "🔴 Fascia SPENTA — tocca per accendere"
    elif _in_finestra(adesso, da, a):
        etichetta = f"🔴 IN CORSO fino alle {a} — tocca per spegnere"
    else:
        etichetta = f"🟢 Fascia attiva {da}–{a} — tocca per spegnere"
    righe = [
        [B(text=etichetta, callback_data="o:toggle")],
        [B(text=f"🕐 Inizio: {da}", callback_data="o:da"),
         B(text=f"🕘 Fine: {a}", callback_data="o:a")],
    ]
    for chiave, etichetta_voce in SCOPES:
        si = await db.get_int(chiave) == 1
        righe.append([B(text=f"{'🟢' if si else '🔴'} {etichetta_voce}",
                        callback_data=f"o:f:{chiave}")])
```
