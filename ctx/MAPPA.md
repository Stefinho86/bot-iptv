bot.py:55: def make_connector(conn_proxy):
bot.py:62: def _create_connector(self, *args, **kwargs):
bot.py:73: def nuova_sessione(proxy, api=None):
bot.py:88: def _mask(url):
bot.py:96: async def _health(_):
bot.py:100: async def start_health_once():
bot.py:112: async def _errori(event: ErrorEvent):
bot.py:134: def build_dispatcher() -> Dispatcher:
bot.py:146: async def _get(url, proxy=None, etichetta=""):
bot.py:163: async def _attendi_rete(bot) -> bool:
bot.py:176: async def _registra_comandi(bot):
bot.py:192: async def _avvisa_admin(bot):
bot.py:211: async def avvisa_admin(bot, solo=None):
bot.py:225: async def run_once():
bot.py:301: async def supervisor():
db.py:152: def now() -> dt.datetime:
db.py:156: async def init():
db.py:190: async def close():
db.py:195: async def log(actor, action, detail=""):
db.py:201: async def all_logs(limit=3000):
db.py:209: async def get_setting(key):
db.py:215: async def get_int(key):
db.py:222: async def get_group_id():
db.py:232: async def set_setting(key, value):
db.py:238: async def is_admin(uid, username=None):
db.py:250: async def add_admin_name(username, by):
db.py:256: async def del_admin_name(username):
db.py:262: async def list_admin_names():
db.py:267: async def add_admin(uid, username, by):
db.py:273: async def del_admin(uid):
db.py:278: async def list_admins():
db.py:283: async def set_anon_verified(chat_id, user_id):
db.py:290: async def get_anon_verified(chat_id):
db.py:295: async def clear_anon_verified(chat_id):
db.py:300: async def clear_anon_by_user(uid):
db.py:305: async def touch_user(uid, username, full_name):
db.py:321: async def get_user(uid):
db.py:326: async def set_next(uid, when):
db.py:332: async def clear_next(uid):
db.py:337: async def ban(uid, reason):
db.py:342: async def unban(uid):
db.py:347: async def find_users(q):
db.py:355: async def find_by_username(name):
db.py:360: async def ensure_user(uid):
db.py:366: async def add_list(kind, payload, label, by):
db.py:376: async def lista_simile(kind, payload):
db.py:389: async def set_test(lid, ok, note):
db.py:395: async def free_count():
db.py:400: async def random_free():
db.py:405: async def random_free_ok():
db.py:411: async def free_lists(limit=15):
db.py:418: async def payload_of(row):
db.py:422: async def assign(lid, uid, expires_at, thanks_deadline=None):
db.py:436: async def get_assignment(aid):
db.py:441: async def pending_thanks(uid):
db.py:450: async def ultima_non_ringraziata(uid):
db.py:459: async def mark_thanked(uid):
db.py:468: async def set_thanked(aid, si):
db.py:481: async def utenti_con_assegnazioni():
db.py:490: async def assegnazioni_utente(uid, limit=25):
db.py:498: async def last_assignment(uid):
db.py:505: async def assignments(limit=20):
db.py:513: async def count_assignments(filtro="all"):
db.py:520: async def assignments_page(offset, limit, filtro="all"):
db.py:540: async def assignments_stats():
db.py:553: async def revoke(aid):
db.py:565: async def stats():
db.py:584: async def all_free_payloads():
db.py:593: async def all_users_list(escludi):
db.py:604: async def banned_users_list():
db.py:611: async def all_users(offset, limit, escludi):
db.py:623: async def count_users(escludi):
db.py:632: async def banned_users(offset, limit):
db.py:639: async def count_banned():
db.py:644: async def all_admins():
db.py:649: async def get_list(lid):
db.py:654: async def free_lists_kind(kind, offset, limit):
db.py:666: async def count_free_kind(kind):
db.py:673: async def set_payload(lid, payload):
db.py:679: async def del_list(lid):
handlers.py:125: class Add(StatesGroup):
handlers.py:135: class SetTxt(StatesGroup):
handlers.py:156: class Ask(StatesGroup):
handlers.py:160: def _ora(valore, fmt="%d/%m/%Y %H:%M"):
handlers.py:166: def _fmt(testo, **valori):
handlers.py:173: def _num(data, idx):
handlers.py:179: def _human(delta):
handlers.py:194: def _tabella(intestazioni, righe, larghezze=None, coda=None):
handlers.py:226: def _giorni_residui(scadenza):
handlers.py:236: async def _silenzio_totale():
handlers.py:240: async def _quadro(s):
handlers.py:251: async def _statistiche_text():
handlers.py:278: def _comandi_text():
handlers.py:329: def _payload_text(kind, p):
handlers.py:339: def _nome(r):
handlers.py:342: def _utente(r):
handlers.py:345: def _pulisci_user(nome):
handlers.py:350: def _link(uid, username):
handlers.py:354: def _etichetta(r, stato=""):
handlers.py:360: def _voce(n, r, bannato=False, motivo=None):
handlers.py:371: def _etichetta_btn(n, r):
handlers.py:382: async def _bot_tag(bot):
handlers.py:388: async def _edit(target, testo, kbd=None):
handlers.py:403: async def _mostra(cb, testo, kbd=None):
handlers.py:425: async def _pubblica(msg, testo, kbd_url, kbd_senza_url, edit=True):
handlers.py:449: async def _esito(cb, errore, nota="", ok_testo=""):
handlers.py:464: async def _avvisa(cb, e):
handlers.py:473: def _forwarded_uid(msg):
handlers.py:486: async def resolve_uid(bot, text):
handlers.py:508: async def _target(msg, raw=None):
handlers.py:514: async def _need_target(msg):
handlers.py:520: async def _stato_text(msg, bot):
handlers.py:547: def _blocchi(testo):
handlers.py:559: def _parse_m3u(testo):
handlers.py:567: def _parse_xtream(testo):
handlers.py:582: def _parse_stalker(testo):
handlers.py:599: def _pulisci(uid):
handlers.py:611: def _barzelletta_interna():
handlers.py:623: def _da_json(dati):
handlers.py:648: async def _barzelletta():
handlers.py:666: def _kbd_privato(me):
handlers.py:671: async def _vai_privato(msg, bot, battuta=True, extra=""):
handlers.py:687: async def _conferma_grazie(msg, bot, registrato=True):
handlers.py:696: async def _reclamo(msg, bot):
handlers.py:707: async def _sono_admin(cb):
handlers.py:721: def _pagine(tot, per=PER_PAGE):
handlers.py:724: def _taglio(righe, page, per=PER_PAGE):
handlers.py:734: def _coppia(data):
handlers.py:749: def _nav_pagine(prefisso, page, pagine):
handlers.py:759: def _numeri_pagina(prefisso, page, pagine):
handlers.py:766: def _coda_pagina():
handlers.py:772: def _chiusura(prefisso, page, pagine):
handlers.py:781: async def _mostra_utenti(msg, page, edit=True, cb=None, nota="", ok_testo=""):
handlers.py:825: async def _mostra_bannati(msg, page, edit=True, cb=None, nota="", ok_testo=""):
handlers.py:867: async def _apri_utenti(cb, page, corrente=None):
handlers.py:873: async def _apri_bannati(cb, page, corrente=None):
handlers.py:879: @page_router.callback_query(F.data == "a:noop")
handlers.py:880: @admin_router.callback_query(F.data == "a:noop")
handlers.py:881: async def cb_noop(cb: CallbackQuery):
handlers.py:884: @page_router.callback_query(F.data == "a:allusers")
handlers.py:885: @admin_router.callback_query(F.data == "a:allusers")
handlers.py:886: async def cb_allusers(cb: CallbackQuery):
handlers.py:889: @page_router.callback_query(F.data.startswith("a:u:"))
handlers.py:890: @admin_router.callback_query(F.data.startswith("a:u:"))
handlers.py:891: async def cb_utenti_pagina(cb: CallbackQuery):
handlers.py:895: @page_router.callback_query(F.data.startswith("lu"))
handlers.py:896: @admin_router.callback_query(F.data.startswith("lu"))
handlers.py:897: async def cb_utenti_vecchio(cb: CallbackQuery):
handlers.py:901: @page_router.callback_query(F.data == "a:banned")
handlers.py:902: @admin_router.callback_query(F.data == "a:banned")
handlers.py:903: async def cb_banned(cb: CallbackQuery):
handlers.py:906: @page_router.callback_query(F.data.startswith("a:n:"))
handlers.py:907: @admin_router.callback_query(F.data.startswith("a:n:"))
handlers.py:908: async def cb_bannati_pagina(cb: CallbackQuery):
handlers.py:912: @page_router.callback_query(F.data.startswith("lp"))
handlers.py:913: @admin_router.callback_query(F.data.startswith("lp"))
handlers.py:914: async def cb_bannati_vecchio(cb: CallbackQuery):
handlers.py:918: @page_router.callback_query(F.data.startswith("lb:"))
handlers.py:919: @admin_router.callback_query(F.data.startswith("lb:"))
handlers.py:920: async def cb_lista_ban(cb: CallbackQuery):
handlers.py:941: def _stato_thanks(r):
handlers.py:953: @admin_router.callback_query(F.data == "a:man")
handlers.py:954: async def cb_man(cb: CallbackQuery):
handlers.py:957: @admin_router.callback_query(F.data.startswith("a:man:"))
handlers.py:958: async def cb_man_pagina(cb: CallbackQuery):
handlers.py:966: async def _man_utenti(cb, page):
handlers.py:1002: @admin_router.callback_query(F.data.startswith("a:manu:"))
handlers.py:1003: async def cb_man_utente(cb: CallbackQuery):
handlers.py:1028: @admin_router.callback_query(F.data.startswith("a:manl:"))
handlers.py:1029: async def cb_man_lista(cb: CallbackQuery):
handlers.py:1055: @admin_router.callback_query(F.data.startswith("a:manset:"))
handlers.py:1056: async def cb_man_set(cb: CallbackQuery):
handlers.py:1083: async def _ask_verify(target, bot, edit=False):
handlers.py:1099: @anon_router.callback_query(F.data == "v:check")
handlers.py:1100: async def cb_check(cb: CallbackQuery):
handlers.py:1106: @anon_router.message(AnonUnverified(), F.text.startswith("/"))
handlers.py:1107: async def anon_cmd(msg: Message, bot: Bot):
handlers.py:1110: @anon_router.callback_query(AnonUnverified())
handlers.py:1111: async def anon_cb(cb: CallbackQuery, bot: Bot):
handlers.py:1116: async def _welcome(msg):
handlers.py:1122: @user_router.message(Command("ping"))
handlers.py:1123: async def ping(msg: Message):
handlers.py:1126: @user_router.message(CommandStart(deep_link=True))
handlers.py:1127: async def start_verify(msg: Message, command: CommandObject, bot: Bot):
handlers.py:1152: @user_router.message(Command("start"))
handlers.py:1153: async def start(msg: Message, bot: Bot):
handlers.py:1163: @user_router.message(Command("mio"))
handlers.py:1164: async def mine(msg: Message):
handlers.py:1184: @user_router.callback_query(F.data == "u:get")
handlers.py:1185: async def cb_get(cb: CallbackQuery, bot: Bot):
handlers.py:1207: @user_router.message(Ringrazia())
handlers.py:1208: async def thanks(msg: Message, bot: Bot):
handlers.py:1226: @user_router.message(Command("lista"))
handlers.py:1227: async def cmd_lista(msg: Message, bot: Bot):
handlers.py:1240: @user_router.message(Trigger(), F.text | F.photo | F.document)
handlers.py:1241: async def mention_any(msg: Message, bot: Bot):
handlers.py:1292: async def _controlla_ringraziamento(bot, uid, aid, minuti, nome, username):
handlers.py:1313: async def _avvisa_punizione(bot, uid, row, minuti, nome, username):
handlers.py:1358: async def deliver(msg, user, bot, adm=False, dove=None):
handlers.py:1466: @admin_router.message(Command("admin"))
handlers.py:1467: async def panel(msg: Message, state: FSMContext):
handlers.py:1472: @admin_router.message(Command("stato"))
handlers.py:1473: async def stato_cmd(msg: Message, bot: Bot, state: FSMContext):
handlers.py:1478: @admin_router.callback_query(F.data == "a:stato")
handlers.py:1479: async def cb_stato(cb: CallbackQuery, bot: Bot):
handlers.py:1484: @admin_router.message(Command("comandi"))
handlers.py:1485: async def comandi_cmd(msg: Message, state: FSMContext):
handlers.py:1489: @admin_router.message(Command("verifica"))
handlers.py:1490: async def verifica_cmd(msg: Message, bot: Bot):
handlers.py:1493: @admin_router.message(Command("deverifica"))
handlers.py:1494: async def deverifica_cmd(msg: Message):
handlers.py:1499: @admin_router.callback_query(F.data == "a:verify")
handlers.py:1500: async def cb_verify(cb: CallbackQuery, bot: Bot):
handlers.py:1504: @admin_router.callback_query(F.data == "a:menu")
handlers.py:1505: async def cb_menu(cb: CallbackQuery, state: FSMContext):
handlers.py:1512: @admin_router.callback_query(F.data == "a:stats")
handlers.py:1513: async def cb_stats(cb: CallbackQuery):
handlers.py:1517: @admin_router.callback_query(F.data == "a:comandi")
handlers.py:1518: async def cb_comandi(cb: CallbackQuery):
handlers.py:1522: @admin_router.callback_query(F.data == "a:reload")
handlers.py:1523: async def cb_reload(cb: CallbackQuery, bot: Bot):
handlers.py:1530: @admin_router.callback_query(F.data == "a:users")
handlers.py:1531: async def cb_users(cb: CallbackQuery, state: FSMContext):
handlers.py:1538: @admin_router.callback_query(F.data == "a:revoca")
handlers.py:1539: async def cb_revoca(cb: CallbackQuery, state: FSMContext):
handlers.py:1546: @admin_router.callback_query(F.data == "a:reset")
handlers.py:1547: async def cb_reset(cb: CallbackQuery, state: FSMContext):
handlers.py:1554: @admin_router.callback_query(F.data == "a:admin_add")
handlers.py:1555: async def cb_admin_add(cb: CallbackQuery, state: FSMContext):
handlers.py:1564: @admin_router.callback_query(F.data == "a:admin_del")
handlers.py:1565: async def cb_admin_del(cb: CallbackQuery, state: FSMContext):
handlers.py:1572: @admin_router.callback_query(F.data == "a:toggle")
handlers.py:1573: async def cb_toggle(cb: CallbackQuery):
handlers.py:1580: async def _fascia_kbd():
handlers.py:1594: async def _fascia_testo():
handlers.py:1601: async def _mostra_fascia(target, edit):
handlers.py:1609: @admin_router.message(Command("orario"))
handlers.py:1610: async def orario_cmd(msg: Message, state: FSMContext):
handlers.py:1614: @admin_router.callback_query(F.data == "a:orario")
handlers.py:1615: async def cb_orario(cb: CallbackQuery, state: FSMContext):
handlers.py:1620: @admin_router.callback_query(F.data == "o:toggle")
handlers.py:1621: async def cb_orario_toggle(cb: CallbackQuery):
handlers.py:1628: @admin_router.callback_query(F.data == "o:totale")
handlers.py:1629: async def cb_orario_totale(cb: CallbackQuery):
handlers.py:1637: @admin_router.message(Command("silenzio"))
handlers.py:1638: async def silenzio_cmd(msg: Message, state: FSMContext):
handlers.py:1650: @admin_router.callback_query(F.data == "o:da")
handlers.py:1651: async def cb_orario_da(cb: CallbackQuery, state: FSMContext):
handlers.py:1659: @admin_router.callback_query(F.data == "o:a")
handlers.py:1660: async def cb_orario_a(cb: CallbackQuery, state: FSMContext):
handlers.py:1668: @admin_router.callback_query(F.data.startswith("o:f:"))
handlers.py:1669: async def cb_orario_flag(cb: CallbackQuery):
handlers.py:1680: async def _salva_orario(msg, state, chiave):
handlers.py:1694: @admin_router.message(SetTxt.sil_da)
handlers.py:1695: async def set_sil_da(msg: Message, state: FSMContext):
handlers.py:1698: @admin_router.message(SetTxt.sil_a)
handlers.py:1699: async def set_sil_a(msg: Message, state: FSMContext):
handlers.py:1729: async def _frasi_kb():
handlers.py:1738: async def _frasi_text():
handlers.py:1766: @admin_router.callback_query(F.data == "a:frasi")
handlers.py:1767: async def cb_frasi(cb: CallbackQuery, state: FSMContext):
handlers.py:1772: @admin_router.callback_query(F.data.startswith("f:"))
handlers.py:1773: async def cb_frase(cb: CallbackQuery, state: FSMContext):
handlers.py:1797: @admin_router.message(StateFilter(
handlers.py:1801: async def set_frase(msg: Message, state: FSMContext):
handlers.py:1818: @admin_router.message(SetTxt.minuti)
handlers.py:1819: async def set_minuti(msg: Message, state: FSMContext):
handlers.py:1835: async def _pun_text():
handlers.py:1851: async def _pun_kb():
handlers.py:1862: @admin_router.callback_query(F.data == "a:pun")
handlers.py:1863: async def cb_pun(cb: CallbackQuery, state: FSMContext):
handlers.py:1868: @admin_router.callback_query(F.data.startswith("pun:"))
handlers.py:1869: async def cb_pun_act(cb: CallbackQuery, state: FSMContext):
handlers.py:1920: @admin_router.message(SetTxt.punizione)
handlers.py:1921: async def set_punizione(msg: Message, state: FSMContext):
handlers.py:1933: @admin_router.message(SetTxt.pun_gruppo)
handlers.py:1934: async def set_pun_gruppo(msg: Message, state: FSMContext):
handlers.py:1942: @admin_router.message(SetTxt.pun_admin)
handlers.py:1943: async def set_pun_admin(msg: Message, state: FSMContext):
handlers.py:1952: async def _joke_text():
handlers.py:1968: async def _joke_kb():
handlers.py:1980: @admin_router.callback_query(F.data == "a:joke")
handlers.py:1981: async def cb_joke(cb: CallbackQuery, state: FSMContext):
handlers.py:1986: @admin_router.callback_query(F.data.startswith("j:"))
handlers.py:1987: async def cb_joke_act(cb: CallbackQuery, state: FSMContext):
handlers.py:2018: @admin_router.message(SetTxt.joke_testo)
handlers.py:2019: async def set_joke_testo(msg: Message, state: FSMContext):
handlers.py:2027: @admin_router.message(SetTxt.joke_api)
handlers.py:2028: async def set_joke_api(msg: Message, state: FSMContext):
handlers.py:2039: @admin_router.message(Command("elenco"))
handlers.py:2040: async def elenco_cmd(msg: Message, state: FSMContext):
handlers.py:2046: @admin_router.message(Command("bannati"))
handlers.py:2047: async def bannati_cmd(msg: Message, state: FSMContext):
handlers.py:2072: def _log_txt(righe):
handlers.py:2084: async def _manda_log(target):
handlers.py:2091: @admin_router.message(Command("log"))
handlers.py:2092: async def log_cmd(msg: Message):
handlers.py:2095: @admin_router.callback_query(F.data == "a:log")
handlers.py:2096: async def cb_log(cb: CallbackQuery):
handlers.py:2102: @admin_router.message(Command("aggiungi"))
handlers.py:2103: async def add_cmd(msg: Message, state: FSMContext):
handlers.py:2107: @admin_router.callback_query(F.data == "a:add")
handlers.py:2108: async def cb_add(cb: CallbackQuery, state: FSMContext):
handlers.py:2131: @admin_router.callback_query(F.data == "a:cancel")
handlers.py:2132: async def add_cancel(cb: CallbackQuery, state: FSMContext):
handlers.py:2138: @admin_router.callback_query(F.data.startswith("a:b:"))
handlers.py:2139: async def cb_back(cb: CallbackQuery, state: FSMContext):
handlers.py:2193: @admin_router.callback_query(F.data.startswith("a:k:"))
handlers.py:2194: async def cb_kind(cb: CallbackQuery, state: FSMContext):
handlers.py:2217: async def _ask_confirm(target, state: FSMContext, item):
handlers.py:2244: async def _mostra_multiplo(target, state: FSMContext, kind, items):
handlers.py:2260: @admin_router.message(Add.m3u, F.text)
handlers.py:2261: async def add_m3u(msg: Message, state: FSMContext):
handlers.py:2270: @admin_router.message(Add.x_server, F.text)
handlers.py:2271: async def add_x_server(msg: Message, state: FSMContext):
handlers.py:2288: @admin_router.message(Add.x_user, F.text)
handlers.py:2289: async def add_x_user(msg: Message, state: FSMContext):
handlers.py:2298: @admin_router.message(Add.x_pass, F.text)
handlers.py:2299: async def add_x_pass(msg: Message, state: FSMContext):
handlers.py:2314: @admin_router.message(Add.s_portal, F.text)
handlers.py:2315: async def add_s_portal(msg: Message, state: FSMContext):
handlers.py:2333: @admin_router.message(Add.s_mac, F.text)
handlers.py:2334: async def add_s_mac(msg: Message, state: FSMContext):
handlers.py:2348: @admin_router.message(StateFilter(Add.m3u, Add.x_server, Add.x_user, Add.x_pass,
handlers.py:2350: async def add_foto_reject(msg: Message):
handlers.py:2355: @admin_router.message(Add.confirm, F.text)
handlers.py:2356: async def confirm_text(msg: Message, state: FSMContext):
handlers.py:2374: @admin_router.callback_query(F.data.startswith("a:mok:"))
handlers.py:2375: async def multi_ok(cb: CallbackQuery, state: FSMContext):
handlers.py:2392: @admin_router.callback_query(F.data.startswith("a:mredo:"))
handlers.py:2393: async def multi_redo(cb: CallbackQuery, state: FSMContext):
handlers.py:2409: @admin_router.callback_query(F.data.startswith("a:ok:"))
handlers.py:2410: async def add_confirm(cb: CallbackQuery, state: FSMContext):
handlers.py:2439: @admin_router.callback_query(F.data.startswith("a:force:"))
handlers.py:2440: async def add_force(cb: CallbackQuery, state: FSMContext):
handlers.py:2457: def _bulk_line(n, it):
handlers.py:2470: def _bulk_summary(cid):
handlers.py:2497: def _bulk_page(cid, page):
handlers.py:2529: @admin_router.message(Add.bulk, F.document | F.photo | F.text)
handlers.py:2530: async def bulk_input(msg: Message, state: FSMContext):
handlers.py:2585: @admin_router.callback_query(F.data.startswith("a:bsel:"))
handlers.py:2586: async def bulk_sel(cb: CallbackQuery):
handlers.py:2594: @admin_router.callback_query(F.data.startswith("a:bpg:"))
handlers.py:2595: async def bulk_page(cb: CallbackQuery):
handlers.py:2603: @admin_router.callback_query(F.data.startswith("a:btg:"))
handlers.py:2604: async def bulk_toggle(cb: CallbackQuery):
handlers.py:2618: @admin_router.callback_query(F.data.startswith("a:ball:"))
handlers.py:2619: async def bulk_back(cb: CallbackQuery):
handlers.py:2627: async def _bulk_test(msg, ids):
handlers.py:2654: @admin_router.callback_query(F.data.startswith("a:bok:"))
handlers.py:2655: async def bulk_confirm(cb: CallbackQuery, state: FSMContext):
handlers.py:2676: @admin_router.message(Command("annulla"))
handlers.py:2677: async def cancel_cmd(msg: Message, state: FSMContext):
handlers.py:2684: @admin_router.message(Command("liberi"))
handlers.py:2685: async def free_cmd(msg: Message, state: FSMContext):
handlers.py:2705: @admin_router.callback_query(F.data == "a:free")
handlers.py:2706: async def cb_free(cb: CallbackQuery):
handlers.py:2710: async def _show_free(cb, kind, page):
handlers.py:2765: @admin_router.callback_query(F.data.in_({"a:freem3u", "a:freextream",
handlers.py:2767: async def cb_free_kind(cb: CallbackQuery):
handlers.py:2773: @admin_router.callback_query(F.data.startswith("a:fp:"))
handlers.py:2774: async def cb_free_page(cb: CallbackQuery):
handlers.py:2779: @admin_router.callback_query(F.data.startswith("a:dtg:"))
handlers.py:2780: async def cb_del_toggle(cb: CallbackQuery):
handlers.py:2790: @admin_router.callback_query(F.data.startswith("a:ddel:"))
handlers.py:2791: async def cb_del_selected(cb: CallbackQuery):
handlers.py:2814: def _stato_corto(r):
handlers.py:2825: async def _hist(target, filtro="all", page=0, edit=False):
handlers.py:2897: @admin_router.message(Command("assegnazioni"))
handlers.py:2898: async def hist_cmd(msg: Message, state: FSMContext):
handlers.py:2905: @admin_router.callback_query(F.data == "a:hist")
handlers.py:2906: async def cb_hist(cb: CallbackQuery):
handlers.py:2911: @admin_router.callback_query(F.data.startswith("a:hist:"))
handlers.py:2912: async def cb_hist_page(cb: CallbackQuery):
handlers.py:2926: @admin_router.callback_query(F.data.startswith("a:rev:"))
handlers.py:2927: async def revoke_cb(cb: CallbackQuery):
handlers.py:2943: @admin_router.message(Command("revoca"))
handlers.py:2944: async def revoca_cmd(msg: Message, state: FSMContext):
handlers.py:2958: @admin_router.message(Command("utenti"))
handlers.py:2959: async def users_cmd(msg: Message, state: FSMContext):
handlers.py:2969: async def _show_users(msg, q):
handlers.py:2991: @admin_router.callback_query(F.data.startswith("u:ban:"))
handlers.py:2992: async def cb_ban(cb: CallbackQuery):
handlers.py:3008: @admin_router.callback_query(F.data.startswith("u:unban:"))
handlers.py:3009: async def cb_unban(cb: CallbackQuery):
handlers.py:3023: @admin_router.message(Command("ban"))
handlers.py:3024: async def ban_cmd(msg: Message, state: FSMContext):
handlers.py:3041: @admin_router.message(Command("unban"))
handlers.py:3042: async def unban_cmd(msg: Message, state: FSMContext):
handlers.py:3057: @admin_router.message(Command("reset"))
handlers.py:3058: async def reset_cmd(msg: Message, state: FSMContext):
handlers.py:3074: async def _add_by(msg, raw):
handlers.py:3091: async def _del_by(msg, raw):
handlers.py:3108: @admin_router.message(Command("admin_add"))
handlers.py:3109: async def admin_add(msg: Message, state: FSMContext):
handlers.py:3121: @admin_router.message(Command("admin_del"))
handlers.py:3122: async def admin_del(msg: Message, state: FSMContext):
handlers.py:3132: async def _show_admins(cb):
handlers.py:3162: @admin_router.callback_query(F.data == "a:alladmins")
handlers.py:3163: async def cb_alladmins(cb: CallbackQuery):
handlers.py:3167: @admin_router.callback_query(F.data.startswith("a:rmadmin:"))
handlers.py:3168: async def cb_rmadmin(cb: CallbackQuery):
handlers.py:3181: @admin_router.callback_query(F.data.startswith("a:rmname:"))
handlers.py:3182: async def cb_rmname(cb: CallbackQuery):
handlers.py:3192: @admin_router.callback_query(F.data.startswith("a:rmname:"))
handlers.py:3193: async def cb_rmname(cb: CallbackQuery):
handlers.py:3202: @admin_router.message(Command("cooldown"))
handlers.py:3203: async def cooldown_cmd(msg: Message, state: FSMContext):
handlers.py:3220: @admin_router.message(Command("setgroup"))
handlers.py:3221: async def setgroup_cmd(msg: Message, state: FSMContext):
handlers.py:3239: @admin_router.message(Command("setlink"))
handlers.py:3240: async def setlink_cmd(msg: Message, state: FSMContext):
handlers.py:3251: @admin_router.message(Command("toggle"))
handlers.py:3252: async def toggle_cmd(msg: Message, state: FSMContext):
handlers.py:3259: async def _settings_kb():
handlers.py:3271: @admin_router.callback_query(F.data == "a:set")
handlers.py:3272: async def cb_set(cb: CallbackQuery, state: FSMContext):
handlers.py:3277: @admin_router.callback_query(F.data == "s:proof")
handlers.py:3278: async def s_proof(cb: CallbackQuery):
handlers.py:3284: @admin_router.callback_query(F.data == "s:gonly")
handlers.py:3285: async def s_gonly(cb: CallbackQuery):
handlers.py:3291: @admin_router.callback_query(F.data == "s:toggle")
handlers.py:3292: async def s_toggle(cb: CallbackQuery):
handlers.py:3298: @admin_router.callback_query(F.data == "s:cool")
handlers.py:3299: async def s_cool(cb: CallbackQuery, state: FSMContext):
handlers.py:3307: @admin_router.callback_query(F.data == "s:group")
handlers.py:3308: async def s_group(cb: CallbackQuery, state: FSMContext):
handlers.py:3315: @admin_router.callback_query(F.data == "s:link")
handlers.py:3316: async def s_link(cb: CallbackQuery, state: FSMContext):
handlers.py:3324: @admin_router.message(Command("esporta"))
handlers.py:3325: async def export_cmd(msg: Message, state: FSMContext):
handlers.py:3335: @admin_router.callback_query(F.data == "a:exp")
handlers.py:3336: async def cb_exp(cb: CallbackQuery):
handlers.py:3346: @admin_router.message(StateFilter(None), F.chat.type == "private",
handlers.py:3348: async def freeform(msg: Message, state: FSMContext):
handlers.py:3355: @admin_router.message(Ask.wait, F.text | F.photo)
handlers.py:3356: async def ask_input(msg: Message, state: FSMContext):
handlers.py:3428: @admin_router.callback_query(F.data.startswith("a:"))
handlers.py:3429: async def cb_fallback_a(cb: CallbackQuery):
handlers.py:3432: @admin_router.callback_query(F.data.startswith("s:"))
handlers.py:3433: async def cb_fallback_s(cb: CallbackQuery):
handlers.py:3436: @admin_router.callback_query(F.data.startswith("o:"))
handlers.py:3437: async def cb_fallback_o(cb: CallbackQuery):
orario.py:34: def _minuti(testo):
orario.py:45: def hhmm(minuti):
orario.py:50: def normalizza(testo):
orario.py:55: async def impostazioni():
orario.py:62: def _in_finestra(quando, da, a):
orario.py:75: async def attiva(quando=None):
orario.py:84: async def consenti(chiave):
orario.py:91: def stato_breve(acceso, da, a):
orario.py:95: def _stato_esteso(acceso, da, a, adesso):
orario.py:103: async def kb():
orario.py:126: async def testo():
orario.py:151: def _valida(da, a):
orario.py:160: async def salva(da, a):
classificatore.py:33: def _foto(msg):
classificatore.py:42: def _risposta_al_bot(msg, bot_id):
classificatore.py:50: async def _menziona(msg, bot, testo):
classificatore.py:66: async def classifica(msg, bot, testo, ha_attesa):
classificatore.py:102: def contiene_grazie(testo):
utils.py:17: def new_token(chat_id):
utils.py:28: def pop_token(t):
utils.py:36: def _event_parts(event):
utils.py:44: async def anon_is_admin(chat_id) -> bool:
utils.py:55: class IsAdmin(BaseFilter):
utils.py:71: class AnonUnverified(BaseFilter):
utils.py:85: async def is_admin_event(event) -> bool:
utils.py:89: async def is_admin_cb(cb) -> bool:
utils.py:101: class Trigger(BaseFilter):
utils.py:135: class NotCommand(BaseFilter):
utils.py:141: class Ringrazia(BaseFilter):
utils.py:170: def _nav(back):
utils.py:175: def nav(back):
utils.py:179: def user_kb(days=None):
utils.py:183: async def admin_menu():
utils.py:205: def free_kinds():
utils.py:216: def kinds():
utils.py:227: def confirm(cid, back="a:add"):
utils.py:236: def doppione(cid, back="a:add"):
utils.py:245: def force(cid, back="a:add"):
utils.py:254: def multiplo(cid, back="a:add"):
utils.py:264: def back():
utils.py:269: def settings_kb(cooldown, proof, enabled, gonly, group_id, fascia):
utils.py:287: def user_row(uid, banned):
utils.py:292: def chat_url(uid, username=None):
utils.py:299: def open_row(uid, username=None):
utils.py:303: async def member_ok(bot, uid):
utils.py:324: async def not_member_text():
utils.py:333: async def join_kb():
services.py:38: def _LANCZOS():
services.py:42: def _ensure_bins():
services.py:64: def _lingue():
services.py:81: def ocr_bytes(data):
services.py:111: def _base(url):
services.py:122: def _xtream(host, user, pwd):
services.py:129: def detect(text):
services.py:176: def preview(item):
services.py:188: def _host_norm(valore):
services.py:198: def _url_norm(u):
services.py:214: def chiavi_lista(kind, p):
services.py:238: class Result:
services.py:243: def _out():
services.py:247: async def grab_frame(url, timeout=20):
services.py:288: async def _primo_frame(urls, blocchi=3):
services.py:301: def _mescola(urls, quanti):
services.py:309: async def _get(session, url, headers=None, timeout=20):
services.py:316: def _canali_m3u(corpo):
services.py:325: async def _test_m3u(session, p):
services.py:347: def _pwd_varianti(pwd):
services.py:361: async def _api_xtream(session, srv, user, pwd, azione=None):
services.py:368: async def _test_xtream(session, p):
services.py:436: async def _test_stalker(session, p):
services.py:476: async def test_list(kind, payload):
services.py:501: def _host_voto(text, host):
services.py:516: def detect_many(text):