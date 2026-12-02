# handlers.py — parte 6/56

```
            "/admin_del-rimuovi un amministratore\n"
            "/verifica-verifica un admin che scrive in anonimo\n"
            "/deverifica-revoca la verifica della chat\n\n"
            "<b>⚙️ Sistema</b>\n"
            "/admin-pannello di controllo\n"
            "/orario-fascia silenzio e cosa resta acceso\n"
            "/silenzio-blocco totale: solo gli admin passano\n"
            "/stato-diagnostica di gruppo, filtro e bot\n"
            "/comandi-questo elenco\n"
            "/cooldown-giorni di attesa tra due liste\n"
            "/setgroup-gruppo autorizzato\n"
            "/setlink-link d'invito del gruppo\n"
            "/toggle-accendi o spegni il bot\n"
            "/annulla-interrompi l'operazione in corso\n\n"
            "<b>✏️ Personalizzazione</b>\n"
            "Nel gruppo il bot non consegna liste: risponde con la barzelletta e il "
            "pulsante per il privato. Le consegne sono solo in privato.\n"
            "Impostazioni → Fascia silenzio: cosa resta acceso nel gruppo, in privato e "
            "nelle notifiche, e il silenzio totale.\n"
            "Impostazioni → Frasi per l'utente: testi inviati agli utenti, invito in "
            "privato, reclamo e minuti per ringraziare.\n"
            "Impostazioni → Punizione mancato ringraziamento: cosa scrivere nel gruppo e "
            "agli admin quando il ringraziamento non arriva.\n"
            "Impostazioni → Barzellette sul tag: barzelletta quando il bot viene taggato "
            "nel gruppo.\n"
            "Pannello → Ringraziamenti manuali: segna a mano un ringraziamento.\n\n"
            "Tutti i comandi sugli utenti accettano ID, @username o inoltro.")

def _payload_text(kind, p):
    if kind == "xtream":
        return (f"Server: <code>{p['server']}</code>\nUtente: <code>{p['username']}</code>\n"
                f"Password: <code>{p['password']}</code>\n\n"
                f"M3U: <code>{p['server']}/get.php?username={p['username']}"
                f"&password={p['password']}&type=m3u_plus</code>")
    if kind == "stalker":
        return f"Portal: <code>{p['portal']}</code>\nMAC: <code>{p['mac']}</code>"
    return f"<code>{p['url']}</code>"

def _nome(r):
    return (r["full_name"] or "").strip() or "(senza nome)"

def _utente(r):
    return f"@{r['username']}" if r["username"] else "no username"

def _pulisci_user(nome):
    n = (nome or "").strip().lstrip("@").strip()
    n = re.sub(r"[^A-Za-z0-9_]", "", n)
    return n[:32]

def _link(uid, username):
    n = _pulisci_user(username)
    return f"https://t.me/{n}" if n else f"tg://user?id={uid}"

def _etichetta(r, stato=""):
    nome = _nome(r)[:9]
    user = _pulisci_user(r["username"])[:9]
    user = f"@{user}" if user else "no username"
    return f"{stato} {nome} {user} · {r['user_id']}"[:48]

def _voce(n, r, bannato=False, motivo=None):
```
