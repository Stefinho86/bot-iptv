# utils.py — parte 5/6

```
        [B(text="❌ Annulla", callback_data="a:cancel")],
    ])


def force(cid, back="a:add"):
    return K(inline_keyboard=[
        [B(text="✅ INSERISCI UGUALMENTE", callback_data=f"a:force:{cid}")],
        [B(text="⬅️ Indietro", callback_data=back)],
        [B(text="🏠 Menu", callback_data="a:menu")],
        [B(text="❌ Annulla", callback_data="a:cancel")],
    ])


def multiplo(cid, back="a:add"):
    return K(inline_keyboard=[
        [B(text="✅ CONFERMA", callback_data=f"a:mok:{cid}")],
        [B(text="🔁 RICOMINCIA", callback_data=f"a:mredo:{cid}")],
        [B(text="⬅️ Indietro", callback_data=back)],
        [B(text="🏠 Menu", callback_data="a:menu")],
        [B(text="❌ Annulla", callback_data="a:cancel")],
    ])


def back():
    return K(inline_keyboard=[[B(text="⬅️ Indietro", callback_data="a:menu")],
                              [B(text="🏠 Menu", callback_data="a:menu")]])


def settings_kb(cooldown, proof, enabled, gonly, group_id, fascia):
    gid = group_id if group_id and group_id != "0" else "non impostato"
    return K(inline_keyboard=[
        [B(text=f"⏳ Attesa: {cooldown} giorni", callback_data="s:cool")],
        [B(text=f"👥 Gruppo: {gid}", callback_data="s:group")],
        [B(text="🔗 Link d'invito", callback_data="s:link")],
        [B(text=f"🖼 Foto di prova: {'ON' if proof else 'OFF'}", callback_data="s:proof")],
        [B(text=f"🚦 Filtro gruppo: {'ON' if gonly else 'OFF'}", callback_data="s:gonly")],
        [B(text=("⚡ Bot: ATTIVO" if enabled else "⛔ Bot: SPENTO"), callback_data="s:toggle")],
        [B(text=f"🌙 {fascia}", callback_data="a:orario")],
        [B(text="✏️ Frasi per l'utente", callback_data="a:frasi")],
        [B(text="⚖️ Punizione mancato ringraziamento", callback_data="a:pun")],
        [B(text="🤡 Barzellette sul tag", callback_data="a:joke")],
        [B(text="⬅️ Indietro", callback_data="a:menu")],
        [B(text="🏠 Menu", callback_data="a:menu")],
    ])


def user_row(uid, banned):
    return [B(text=("✅ Sblocca" if banned else "🚫 Banna"),
              callback_data=f"u:{'unban' if banned else 'ban'}:{uid}")]


def chat_url(uid, username=None):
    n = re.sub(r"[^A-Za-z0-9_]", "", username or "")[:32]
    if n:
        return f"https://t.me/{n}"
    return f"tg://user?id={uid}"


def open_row(uid, username=None):
    return B(text="💬 Apri chat", url=chat_url(uid, username))
```
