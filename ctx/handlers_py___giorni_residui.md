# handlers.py — _giorni_residui

```
def _giorni_residui(scadenza):
    if not scadenza:
        return "—"
    delta = (scadenza - dt.datetime.now(dt.timezone.utc)).days
    if delta < 0:
        return f"scaduta da {-delta}g"
    if delta == 0:
        return "oggi"
    return f"{delta}g"

```
