# db.py — parte 2/12

```
    "sil_g_ringraziamenti": "1",
    "sil_g_conferme": "1",
    "sil_g_barzellette": "0",
    "sil_p_libere": "1",
    "sil_p_liste": "1",
    "sil_p_conferme": "1",
    "sil_n_avvisi": "1",
    "sil_n_punizioni": "1",
    "punizione": "ammonizione",
    "pun_gruppo": ("⚠️ {user} — non hai rispettato il regolamento del gruppo: "
                   "non hai ringraziato entro {minuti} minuti.\n\n"
                   "Punizione prevista: <b>{punizione}</b>\n"
                   "La applica un admin."),
    "pun_admin": ("⚖️ <b>Punizione da applicare</b>\n\n"
                  "Utente: {name}\n"
                  "Username: {user}\n"
                  "ID: <code>{id}</code>\n"
                  "Lista: #{lista}\n"
                  "Motivo: nessun ringraziamento entro {minuti} minuti.\n\n"
                  "Da applicare: <b>{punizione}</b>\n"
                  "{quando}"),
    "joke_on": "1",
    "joke_api": "https://raw.githubusercontent.com/marchrius/Battute.json/master/battute.json",
    "joke_testo": "Coglionazzo! 😂❤️",
    "ph_privato": ("🍿 {name}, le liste le do <b>solo in privato</b>.\n"
                   "Aprimi qui sotto, premi START e te la mando subito. 😉"),
    "ph_reclamo": ("🔧 Ok {name}, la segno come <b>non funzionante</b>.\n\n"
                   "Mandami qui lo screenshot e un grazie taggando {bot}: così gli admin "
                   "la ritirano e te ne danno un'altra. 🙏"),
    "welcome": ("👋 Ciao {name}!\n\n"
                "Benvenuto nel canale liste. 🎬\n"
                "Premi il pulsante qui sotto per ricevere la tua lista IPTV: "
                "una ogni {days} giorni.\n\n"
                "🍿 Buona visione!"),
    "ph_consegna": ("🎁 <b>Ecco la tua lista, {name}!</b>\n"
                    "Se funziona come deve, fammelo sapere nel gruppo: "
                    "è l'unica prova che il lavoro è buono. 💪\n\n"
                    "🍿 Buona visione!"),
    "ph_richiesta": ("⏱ <b>{minuti} minuti di tempo</b>, {name}!\n\n"
                     "📸 Manda nel gruppo lo <b>screenshot</b> della lista che funziona "
                     "e un grazie, taggando {bot}.\n\n"
                     "🏆 Così gli admin sanno che la lista è valida e tu resti in regola.\n"
                     "❗ Se non lo fai in tempo, parte un avviso automatico."),
    "ph_ok": ("🙏 <b>Grazie {name}!</b>\n"
              "Ringraziamento registrato, sei un grande. ⭐"),
    "ph_ko": ("⏰ {name}, non ho visto il tuo ringraziamento nel gruppo.\n\n"
              "📸 Manda lo screenshot e un grazie taggando {bot}, così sistemi tutto. 🙏"),
    "deny_text": ("⏳ Hai già ricevuto una lista, {name}.\n"
                  "Potrai chiederne un'altra <b>{when}</b> (tra {left}). 🍿"),
    "not_member": ("⛔ Per usare il bot devi essere nel gruppo ufficiale.\n\n"
                   "👉 Entra qui: {link}\n"
                   "Poi riprova con /start. 🚀"),
    "no_lists": ("📭 Al momento non ci sono liste disponibili, {name}.\n"
                 "Riprova più tardi, sto rifornendo. ⏳"),
    "broken_all": ("🛠 Nessuna lista ha superato il test, {name}.\n"
                   "Avvisa un admin, ci stiamo lavorando. 🔧"),
}

VECCHIE_FRASI = {
    "welcome": ("Ciao {name}!\n\n"
```
