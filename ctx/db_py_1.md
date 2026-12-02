# db.py — parte 1/5

```
import datetime as dt
import json

import asyncpg

import config
from services import chiavi_lista

SCHEMA = """
CREATE TABLE IF NOT EXISTS admins(
  user_id BIGINT PRIMARY KEY, username TEXT, added_by BIGINT, added_at TIMESTAMPTZ NOT NULL);

CREATE TABLE IF NOT EXISTS admin_names(
  username TEXT PRIMARY KEY, added_by BIGINT, added_at TIMESTAMPTZ NOT NULL);

CREATE TABLE IF NOT EXISTS users(
  user_id BIGINT PRIMARY KEY, username TEXT, full_name TEXT, first_seen TIMESTAMPTZ NOT NULL,
  last_request TIMESTAMPTZ, next_available TIMESTAMPTZ,
  banned BOOLEAN NOT NULL DEFAULT FALSE, ban_reason TEXT);

CREATE TABLE IF NOT EXISTS lists(
  id SERIAL PRIMARY KEY, kind TEXT NOT NULL, payload JSONB NOT NULL, label TEXT,
  status TEXT NOT NULL DEFAULT 'free', added_by BIGINT, added_at TIMESTAMPTZ NOT NULL,
  tested BOOLEAN NOT NULL DEFAULT FALSE, test_ok BOOLEAN NOT NULL DEFAULT FALSE, test_note TEXT,
    scadenza TIMESTAMPTZ);

CREATE TABLE IF NOT EXISTS assignments(
  id SERIAL PRIMARY KEY, list_id INTEGER NOT NULL, user_id BIGINT NOT NULL,
  assigned_at TIMESTAMPTZ NOT NULL, expires_at TIMESTAMPTZ, revoked BOOLEAN NOT NULL DEFAULT FALSE,
  thanks_deadline TIMESTAMPTZ, thanked_at TIMESTAMPTZ);

CREATE TABLE IF NOT EXISTS anon_verified(
  chat_id BIGINT PRIMARY KEY, user_id BIGINT NOT NULL, verified_at TIMESTAMPTZ NOT NULL);

CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);

CREATE TABLE IF NOT EXISTS logs(
  id SERIAL PRIMARY KEY, ts TIMESTAMPTZ NOT NULL, actor BIGINT, action TEXT NOT NULL, detail TEXT);

CREATE INDEX IF NOT EXISTS idx_lists_status ON lists(status);
CREATE INDEX IF NOT EXISTS idx_assign_user ON assignments(user_id);
CREATE INDEX IF NOT EXISTS idx_assign_when ON assignments(assigned_at DESC);
"""

DEFAULTS = {
    "cooldown_days": "7",
    "enabled": "1",
    "send_proof": "1",
    "max_attempts": "3",
    "anon_ttl_min": "120",
    "group_id": "0",
    "group_only": "1",
    "group_link": "",
    "thanks_min": "10",
    "lista_validita_giorni": "30",
    "silenzio_on": "0",
    "silenzio_da": "00:00",
    "silenzio_a": "07:00",
    "sil_totale": "0",
    "sil_g_liste": "1",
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
                "Premi il pulsante per ricevere una lista IPTV. Una lista ogni {days} giorni."),
    "ph_consegna": ("Ecco la tua lista, {name}. Se funziona come deve, fammelo sapere nel "
                    "gruppo: è la nostra unica prova che il lavoro è buono. 🎬"),
    "ph_richiesta": ("⏱ <b>Hai {minuti} minuti</b> per ringraziare nel gruppo: manda lo "
                     "<b>screenshot</b> della lista che funziona e una frase di ringraziamento, "
                     "taggando {bot}.\n\nSe non lo fai in tempo, parto con un avviso "
                     "automatico agli admin."),
    "ph_ok": "🙏 Grazie {name}, ringraziamento registrato. Così si fa.",
    "ph_ko": ("⏱ Non ho visto il tuo ringraziamento nel gruppo, {name}. Manda lo screenshot "
              "e un grazie taggando {bot}, così gli admin sanno che la lista va bene."),
    "deny_text": ("Hai gia ricevuto una lista. Potrai richiederne un'altra <b>{when}</b> "
                  "(tra {left})."),
    "not_member": ("Per usare questo bot devi essere membro del gruppo ufficiale. "
                   "Entra nel gruppo, poi riprova con /start."),
    "no_lists": "Al momento non ci sono liste disponibili. Riprova piu tardi.",
    "broken_all": "Nessuna lista ha superato il test. Avvisa un admin.",
    "joke_testo": ("Coglionazzo! 😂❤️\n"
                   "Mi devi scrivere in privato se vuoi una lista! 🍿😉"),
}

FRASI_CHIAVI = list(VECCHIE_FRASI)

PHRASE_VER = "5"

VECCHIA_API = "https://italian-jokes.vercel.app/api/jokes"

NUOVA_API = "https://raw.githubusercontent.com/marchrius/Battute.json/master/battute.json"

_pool = None

```
