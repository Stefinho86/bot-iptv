# handlers.py — _bulk_summary

```
def _bulk_summary(cid):
    d = BULK[cid]
    items = d["items"]
    per_tipo = {}
    for it in items:
        per_tipo[it["kind"]] = per_tipo.get(it["kind"], 0) + 1
    righe = "\n".join(f"• {k}: {v}" for k, v in sorted(per_tipo.items()))
    anteprima = "\n".join(_bulk_line(n, it) for n, it in enumerate(items[:10], 1))
    extra = f"\n… e altre {len(items) - 10}" if len(items) > 10 else ""
    dup = f" ({d['dup']} duplicate scartate)" if d.get("dup") else ""
    gia = ""
    if d.get("dub"):
        gia = (f"\n⚠️ <b>{len(d['dub'])}</b> risultano già in archivio: sono "
               f"deselezionate, riattivabili da «Scegli quali».")
    testo = (f"Ho letto il contenuto e riconosciuto <b>{len(items)}</b> liste valide{dup}:\n"
             f"{righe}\n\n<b>Anteprima</b>\n{anteprima}{extra}{gia}\n\n"
             f"Posso salvarle tutte, oppure scegli tu quali tenere.")
    kbd = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"✅ SALVA TUTTE ({len(items)})",
                              callback_data=f"a:bok:{cid}")],
        [InlineKeyboardButton(text="☑️ SCEGLI QUALI", callback_data=f"a:bsel:{cid}")],
        [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:add")],
        [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
        [InlineKeyboardButton(text="❌ Annulla", callback_data="a:cancel")],
    ])
    return testo, kbd

```
