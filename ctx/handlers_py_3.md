# handlers.py — parte 3/58

```
]

_ULTIMA = [""]

class Add(StatesGroup):
    m3u = State()
    x_server = State()
    x_user = State()
    x_pass = State()
    s_portal = State()
    s_mac = State()
    confirm = State()
    bulk = State()

class SetTxt(StatesGroup):
    welcome = State()
    deny = State()
    not_member = State()
    consegna = State()
    richiesta = State()
    ok = State()
    ko = State()
    nolist = State()
    broken = State()
    privato = State()
    reclamo = State()
    minuti = State()
    punizione = State()
    pun_gruppo = State()
    pun_admin = State()
    joke_testo = State()
    joke_api = State()
    sil_da = State()
    sil_a = State()

class Ask(StatesGroup):
    wait = State()

# ==================== AIUTI ====================
def _ora(valore, fmt="%d/%m/%Y %H:%M"):
    try:
        return valore.astimezone(ROMA).strftime(fmt)
    except Exception:
        return "-"

def _fmt(testo, **valori):
    """Riempie solo i segnaposto conosciuti. Le graffe estranee restano scritte."""
    def sostituisci(m):
        chiave = m.group(1)
        return str(valori[chiave]) if chiave in valori else m.group(0)
    return SEGNAPOSTO_RE.sub(sostituisci, testo or "")

def _num(data, idx):
    try:
        return int((data or "").split(":")[idx])
    except Exception:
        return 0

def _human(delta):
    s = int(delta.total_seconds())
```
