# handlers.py — _stato_corto

```
def _stato_corto(r):
    if r["revoked"]:
        return "🚫"
    if r["thanked_at"]:
        return "✅ " + _ora(r["thanked_at"], "%H:%M")
    if r["thanks_deadline"]:
        manca = (r["thanks_deadline"] - dt.datetime.now(dt.timezone.utc)).total_seconds()
        return f"⏳ {max(1, int(manca // 60))}m" if manca > 0 else "❌"
    return "—"


```
