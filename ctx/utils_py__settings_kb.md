# utils.py — settings_kb

```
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


```
