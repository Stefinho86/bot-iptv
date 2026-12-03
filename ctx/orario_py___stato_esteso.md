# orario.py — _stato_esteso

```
def _stato_esteso(acceso, da, a, adesso):
    if not acceso:
        return "⚪ Spenta — il bot risponde a qualsiasi ora."
    if _in_finestra(adesso, da, a):
        return f"🔴 IN CORSO ADESSO, fino alle {a}."
    return f"🟢 Impostata {da}–{a}, fuori orario."


```
