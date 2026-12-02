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
handlers.py:1458: @admin_router.message(Command("admin"))
handlers.py:1459: async def panel(msg: Message, state: FSMContext):
handlers.py:1464: @admin_router.message(Command("stato"))
handlers.py:1465: async def stato_cmd(msg: Message, bot: Bot, state: FSMContext):
handlers.py:1470: @admin_router.callback_query(F.data == "a:stato")
handlers.py:1471: async def cb_stato(cb: CallbackQuery, bot: Bot):
handlers.py:1476: @admin_router.message(Command("comandi"))
handlers.py:1477: async def comandi_cmd(msg: Message, state: FSMContext):
handlers.py:1481: @admin_router.message(Command("verifica"))
handlers.py:1482: async def verifica_cmd(msg: Message, bot: Bot):
handlers.py:1485: @admin_router.message(Command("deverifica"))
handlers.py:1486: async def deverifica_cmd(msg: Message):
handlers.py:1491: @admin_router.callback_query(F.data == "a:verify")
handlers.py:1492: async def cb_verify(cb: CallbackQuery, bot: Bot):
handlers.py:1496: @admin_router.callback_query(F.data == "a:menu")
handlers.py:1497: async def cb_menu(cb: CallbackQuery, state: FSMContext):
handlers.py:1504: @admin_router.callback_query(F.data == "a:stats")
handlers.py:1505: async def cb_stats(cb: CallbackQuery):
handlers.py:1509: @admin_router.callback_query(F.data == "a:comandi")
handlers.py:1510: async def cb_comandi(cb: CallbackQuery):
handlers.py:1514: @admin_router.callback_query(F.data == "a:reload")
handlers.py:1515: async def cb_reload(cb: CallbackQuery, bot: Bot):
handlers.py:1522: @admin_router.callback_query(F.data == "a:users")
handlers.py:1523: async def cb_users(cb: CallbackQuery, state: FSMContext):
handlers.py:1530: @admin_router.callback_query(F.data == "a:revoca")
handlers.py:1531: async def cb_revoca(cb: CallbackQuery, state: FSMContext):
handlers.py:1538: @admin_router.callback_query(F.data == "a:reset")
handlers.py:1539: async def cb_reset(cb: CallbackQuery, state: FSMContext):
handlers.py:1546: @admin_router.callback_query(F.data == "a:admin_add")
handlers.py:1547: async def cb_admin_add(cb: CallbackQuery, state: FSMContext):
handlers.py:1556: @admin_router.callback_query(F.data == "a:admin_del")
handlers.py:1557: async def cb_admin_del(cb: CallbackQuery, state: FSMContext):
handlers.py:1564: @admin_router.callback_query(F.data == "a:toggle")
handlers.py:1565: async def cb_toggle(cb: CallbackQuery):
handlers.py:1572: async def _fascia_kbd():
handlers.py:1586: async def _fascia_testo():
handlers.py:1593: async def _mostra_fascia(target, edit):
handlers.py:1601: @admin_router.message(Command("orario"))
handlers.py:1602: async def orario_cmd(msg: Message, state: FSMContext):
handlers.py:1606: @admin_router.callback_query(F.data == "a:orario")
handlers.py:1607: async def cb_orario(cb: CallbackQuery, state: FSMContext):
handlers.py:1612: @admin_router.callback_query(F.data == "o:toggle")
handlers.py:1613: async def cb_orario_toggle(cb: CallbackQuery):
handlers.py:1620: @admin_router.callback_query(F.data == "o:totale")
handlers.py:1621: async def cb_orario_totale(cb: CallbackQuery):
handlers.py:1629: @admin_router.message(Command("silenzio"))
handlers.py:1630: async def silenzio_cmd(msg: Message, state: FSMContext):
handlers.py:1642: @admin_router.callback_query(F.data == "o:da")
handlers.py:1643: async def cb_orario_da(cb: CallbackQuery, state: FSMContext):
handlers.py:1651: @admin_router.callback_query(F.data == "o:a")
handlers.py:1652: async def cb_orario_a(cb: CallbackQuery, state: FSMContext):
handlers.py:1660: @admin_router.callback_query(F.data.startswith("o:f:"))
handlers.py:1661: async def cb_orario_flag(cb: CallbackQuery):
handlers.py:1672: async def _salva_orario(msg, state, chiave):
handlers.py:1686: @admin_router.message(SetTxt.sil_da)
handlers.py:1687: async def set_sil_da(msg: Message, state: FSMContext):
handlers.py:1690: @admin_router.message(SetTxt.sil_a)
handlers.py:1691: async def set_sil_a(msg: Message, state: FSMContext):
handlers.py:1721: async def _frasi_kb():
handlers.py:1730: async def _frasi_text():
handlers.py:1758: @admin_router.callback_query(F.data == "a:frasi")
handlers.py:1759: async def cb_frasi(cb: CallbackQuery, state: FSMContext):
handlers.py:1764: @admin_router.callback_query(F.data.startswith("f:"))
handlers.py:1765: async def cb_frase(cb: CallbackQuery, state: FSMContext):
handlers.py:1789: @admin_router.message(StateFilter(
handlers.py:1793: async def set_frase(msg: Message, state: FSMContext):
handlers.py:1810: @admin_router.message(SetTxt.minuti)
handlers.py:1811: async def set_minuti(msg: Message, state: FSMContext):
handlers.py:1827: async def _pun_text():
handlers.py:1843: async def _pun_kb():
handlers.py:1854: @admin_router.callback_query(F.data == "a:pun")
handlers.py:1855: async def cb_pun(cb: CallbackQuery, state: FSMContext):
handlers.py:1860: @admin_router.callback_query(F.data.startswith("pun:"))
handlers.py:1861: async def cb_pun_act(cb: CallbackQuery, state: FSMContext):
handlers.py:1912: @admin_router.message(SetTxt.punizione)
handlers.py:1913: async def set_punizione(msg: Message, state: FSMContext):
handlers.py:1925: @admin_router.message(SetTxt.pun_gruppo)
handlers.py:1926: async def set_pun_gruppo(msg: Message, state: FSMContext):
handlers.py:1934: @admin_router.message(SetTxt.pun_admin)
handlers.py:1935: async def set_pun_admin(msg: Message, state: FSMContext):
handlers.py:1944: async def _joke_text():
handlers.py:1960: async def _joke_kb():
handlers.py:1972: @admin_router.callback_query(F.data == "a:joke")
handlers.py:1973: async def cb_joke(cb: CallbackQuery, state: FSMContext):
handlers.py:1978: @admin_router.callback_query(F.data.startswith("j:"))
handlers.py:1979: async def cb_joke_act(cb: CallbackQuery, state: FSMContext):
handlers.py:2010: @admin_router.message(SetTxt.joke_testo)
handlers.py:2011: async def set_joke_testo(msg: Message, state: FSMContext):
handlers.py:2019: @admin_router.message(SetTxt.joke_api)
handlers.py:2020: async def set_joke_api(msg: Message, state: FSMContext):
handlers.py:2031: @admin_router.message(Command("elenco"))
handlers.py:2032: async def elenco_cmd(msg: Message, state: FSMContext):
handlers.py:2038: @admin_router.message(Command("bannati"))
handlers.py:2039: async def bannati_cmd(msg: Message, state: FSMContext):
handlers.py:2064: def _log_txt(righe):
handlers.py:2076: async def _manda_log(target):
handlers.py:2083: @admin_router.message(Command("log"))
handlers.py:2084: async def log_cmd(msg: Message):
handlers.py:2087: @admin_router.callback_query(F.data == "a:log")
handlers.py:2088: async def cb_log(cb: CallbackQuery):
handlers.py:2094: @admin_router.message(Command("aggiungi"))
handlers.py:2095: async def add_cmd(msg: Message, state: FSMContext):
handlers.py:2099: @admin_router.callback_query(F.data == "a:add")
handlers.py:2100: async def cb_add(cb: CallbackQuery, state: FSMContext):
handlers.py:2123: @admin_router.callback_query(F.data == "a:cancel")
handlers.py:2124: async def add_cancel(cb: CallbackQuery, state: FSMContext):
handlers.py:2130: @admin_router.callback_query(F.data.startswith("a:b:"))
handlers.py:2131: async def cb_back(cb: CallbackQuery, state: FSMContext):
handlers.py:2185: @admin_router.callback_query(F.data.startswith("a:k:"))
handlers.py:2186: async def cb_kind(cb: CallbackQuery, state: FSMContext):
handlers.py:2209: async def _ask_confirm(target, state: FSMContext, item):
handlers.py:2236: async def _mostra_multiplo(target, state: FSMContext, kind, items):
handlers.py:2252: @admin_router.message(Add.m3u, F.text)
handlers.py:2253: async def add_m3u(msg: Message, state: FSMContext):
handlers.py:2262: @admin_router.message(Add.x_server, F.text)
handlers.py:2263: async def add_x_server(msg: Message, state: FSMContext):
handlers.py:2280: @admin_router.message(Add.x_user, F.text)
handlers.py:2281: async def add_x_user(msg: Message, state: FSMContext):
handlers.py:2290: @admin_router.message(Add.x_pass, F.text)
handlers.py:2291: async def add_x_pass(msg: Message, state: FSMContext):
handlers.py:2306: @admin_router.message(Add.s_portal, F.text)
handlers.py:2307: async def add_s_portal(msg: Message, state: FSMContext):
handlers.py:2325: @admin_router.message(Add.s_mac, F.text)
handlers.py:2326: async def add_s_mac(msg: Message, state: FSMContext):
handlers.py:2340: @admin_router.message(StateFilter(Add.m3u, Add.x_server, Add.x_user, Add.x_pass,
handlers.py:2342: async def add_foto_reject(msg: Message):
handlers.py:2347: @admin_router.message(Add.confirm, F.text)
handlers.py:2348: async def confirm_text(msg: Message, state: FSMContext):
handlers.py:2366: @admin_router.callback_query(F.data.startswith("a:mok:"))
handlers.py:2367: async def multi_ok(cb: CallbackQuery, state: FSMContext):
handlers.py:2384: @admin_router.callback_query(F.data.startswith("a:mredo:"))
handlers.py:2385: async def multi_redo(cb: CallbackQuery, state: FSMContext):
handlers.py:2401: @admin_router.callback_query(F.data.startswith("a:ok:"))
handlers.py:2402: async def add_confirm(cb: CallbackQuery, state: FSMContext):
handlers.py:2431: @admin_router.callback_query(F.data.startswith("a:force:"))
handlers.py:2432: async def add_force(cb: CallbackQuery, state: FSMContext):
handlers.py:2449: def _bulk_line(n, it):
handlers.py:2462: def _bulk_summary(cid):
handlers.py:2489: def _bulk_page(cid, page):
handlers.py:2521: @admin_router.message(Add.bulk, F.document | F.photo | F.text)
handlers.py:2522: async def bulk_input(msg: Message, state: FSMContext):
handlers.py:2577: @admin_router.callback_query(F.data.startswith("a:bsel:"))
handlers.py:2578: async def bulk_sel(cb: CallbackQuery):
handlers.py:2586: @admin_router.callback_query(F.data.startswith("a:bpg:"))
handlers.py:2587: async def bulk_page(cb: CallbackQuery):
handlers.py:2595: @admin_router.callback_query(F.data.startswith("a:btg:"))
handlers.py:2596: async def bulk_toggle(cb: CallbackQuery):
handlers.py:2610: @admin_router.callback_query(F.data.startswith("a:ball:"))
handlers.py:2611: async def bulk_back(cb: CallbackQuery):
handlers.py:2619: async def _bulk_test(msg, ids):
handlers.py:2646: @admin_router.callback_query(F.data.startswith("a:bok:"))
handlers.py:2647: async def bulk_confirm(cb: CallbackQuery, state: FSMContext):
handlers.py:2668: @admin_router.message(Command("annulla"))
handlers.py:2669: async def cancel_cmd(msg: Message, state: FSMContext):
handlers.py:2676: @admin_router.message(Command("liberi"))
handlers.py:2677: async def free_cmd(msg: Message, state: FSMContext):
handlers.py:2697: @admin_router.callback_query(F.data == "a:free")
handlers.py:2698: async def cb_free(cb: CallbackQuery):
handlers.py:2702: async def _show_free(cb, kind, page):
handlers.py:2757: @admin_router.callback_query(F.data.in_({"a:freem3u", "a:freextream",
handlers.py:2759: async def cb_free_kind(cb: CallbackQuery):
handlers.py:2765: @admin_router.callback_query(F.data.startswith("a:fp:"))
handlers.py:2766: async def cb_free_page(cb: CallbackQuery):
handlers.py:2771: @admin_router.callback_query(F.data.startswith("a:dtg:"))
handlers.py:2772: async def cb_del_toggle(cb: CallbackQuery):
handlers.py:2782: @admin_router.callback_query(F.data.startswith("a:ddel:"))
handlers.py:2783: async def cb_del_selected(cb: CallbackQuery):
handlers.py:2806: def _stato_corto(r):
handlers.py:2817: async def _hist(target, filtro="all", page=0, edit=False):
handlers.py:2889: @admin_router.message(Command("assegnazioni"))
handlers.py:2890: async def hist_cmd(msg: Message, state: FSMContext):
handlers.py:2897: @admin_router.callback_query(F.data == "a:hist")
handlers.py:2898: async def cb_hist(cb: CallbackQuery):
handlers.py:2903: @admin_router.callback_query(F.data.startswith("a:hist:"))
handlers.py:2904: async def cb_hist_page(cb: CallbackQuery):
handlers.py:2918: @admin_router.callback_query(F.data.startswith("a:rev:"))
handlers.py:2919: async def revoke_cb(cb: CallbackQuery):
handlers.py:2935: @admin_router.message(Command("revoca"))
handlers.py:2936: async def revoca_cmd(msg: Message, state: FSMContext):
handlers.py:2950: @admin_router.message(Command("utenti"))
handlers.py:2951: async def users_cmd(msg: Message, state: FSMContext):
handlers.py:2961: async def _show_users(msg, q):
handlers.py:2983: @admin_router.callback_query(F.data.startswith("u:ban:"))
handlers.py:2984: async def cb_ban(cb: CallbackQuery):
handlers.py:3000: @admin_router.callback_query(F.data.startswith("u:unban:"))
handlers.py:3001: async def cb_unban(cb: CallbackQuery):
handlers.py:3015: @admin_router.message(Command("ban"))
handlers.py:3016: async def ban_cmd(msg: Message, state: FSMContext):
handlers.py:3033: @admin_router.message(Command("unban"))
handlers.py:3034: async def unban_cmd(msg: Message, state: FSMContext):
handlers.py:3049: @admin_router.message(Command("reset"))
handlers.py:3050: async def reset_cmd(msg: Message, state: FSMContext):
handlers.py:3066: async def _add_by(msg, raw):
handlers.py:3083: async def _del_by(msg, raw):
handlers.py:3100: @admin_router.message(Command("admin_add"))
handlers.py:3101: async def admin_add(msg: Message, state: FSMContext):
handlers.py:3113: @admin_router.message(Command("admin_del"))
handlers.py:3114: async def admin_del(msg: Message, state: FSMContext):
handlers.py:3124: async def _show_admins(cb):
handlers.py:3154: @admin_router.callback_query(F.data == "a:alladmins")
handlers.py:3155: async def cb_alladmins(cb: CallbackQuery):
handlers.py:3159: @admin_router.callback_query(F.data.startswith("a:rmadmin:"))
handlers.py:3160: async def cb_rmadmin(cb: CallbackQuery):
handlers.py:3173: @admin_router.callback_query(F.data.startswith("a:rmname:"))
handlers.py:3174: async def cb_rmname(cb: CallbackQuery):
handlers.py:3184: @admin_router.callback_query(F.data.startswith("a:rmname:"))
handlers.py:3185: async def cb_rmname(cb: CallbackQuery):
handlers.py:3194: @admin_router.message(Command("cooldown"))
handlers.py:3195: async def cooldown_cmd(msg: Message, state: FSMContext):
handlers.py:3212: @admin_router.message(Command("setgroup"))
handlers.py:3213: async def setgroup_cmd(msg: Message, state: FSMContext):
handlers.py:3231: @admin_router.message(Command("setlink"))
handlers.py:3232: async def setlink_cmd(msg: Message, state: FSMContext):
handlers.py:3243: @admin_router.message(Command("toggle"))
handlers.py:3244: async def toggle_cmd(msg: Message, state: FSMContext):
handlers.py:3251: async def _settings_kb():
handlers.py:3263: @admin_router.callback_query(F.data == "a:set")
handlers.py:3264: async def cb_set(cb: CallbackQuery, state: FSMContext):
handlers.py:3269: @admin_router.callback_query(F.data == "s:proof")
handlers.py:3270: async def s_proof(cb: CallbackQuery):
handlers.py:3276: @admin_router.callback_query(F.data == "s:gonly")
handlers.py:3277: async def s_gonly(cb: CallbackQuery):
handlers.py:3283: @admin_router.callback_query(F.data == "s:toggle")
handlers.py:3284: async def s_toggle(cb: CallbackQuery):
handlers.py:3290: @admin_router.callback_query(F.data == "s:cool")
handlers.py:3291: async def s_cool(cb: CallbackQuery, state: FSMContext):
handlers.py:3299: @admin_router.callback_query(F.data == "s:group")
handlers.py:3300: async def s_group(cb: CallbackQuery, state: FSMContext):
handlers.py:3307: @admin_router.callback_query(F.data == "s:link")
handlers.py:3308: async def s_link(cb: CallbackQuery, state: FSMContext):
handlers.py:3316: @admin_router.message(Command("esporta"))
handlers.py:3317: async def export_cmd(msg: Message, state: FSMContext):
handlers.py:3327: @admin_router.callback_query(F.data == "a:exp")
handlers.py:3328: async def cb_exp(cb: CallbackQuery):
handlers.py:3338: @admin_router.message(StateFilter(None), F.chat.type == "private",
handlers.py:3340: async def freeform(msg: Message, state: FSMContext):
handlers.py:3347: @admin_router.message(Ask.wait, F.text | F.photo)
handlers.py:3348: async def ask_input(msg: Message, state: FSMContext):
handlers.py:3420: @admin_router.callback_query(F.data.startswith("a:"))
handlers.py:3421: async def cb_fallback_a(cb: CallbackQuery):
handlers.py:3424: @admin_router.callback_query(F.data.startswith("s:"))
handlers.py:3425: async def cb_fallback_s(cb: CallbackQuery):
handlers.py:3428: @admin_router.callback_query(F.data.startswith("o:"))
handlers.py:3429: async def cb_fallback_o(cb: CallbackQuery):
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
services.py:37: def _LANCZOS():
services.py:41: def _ensure_bins():
services.py:63: def _lingue():
services.py:80: def ocr_bytes(data):
services.py:110: def _base(url):
services.py:121: def _xtream(host, user, pwd):
services.py:128: def detect(text):
services.py:175: def preview(item):
services.py:187: def _host_norm(valore):
services.py:197: def _url_norm(u):
services.py:213: def chiavi_lista(kind, p):
services.py:237: class Result:
services.py:242: def _out():
services.py:246: async def grab_frame(url, timeout=20):
services.py:287: async def _primo_frame(urls, blocchi=3):
services.py:300: def _mescola(urls, quanti):
services.py:308: async def _get(session, url, headers=None, timeout=20):
services.py:315: def _canali_m3u(corpo):
services.py:324: async def _test_m3u(session, p):
services.py:340: def _pwd_varianti(pwd):
services.py:354: async def _api_xtream(session, srv, user, pwd, azione=None):
services.py:361: async def _test_xtream(session, p):
services.py:433: async def _test_stalker(session, p):
services.py:473: async def test_list(kind, payload):
services.py:498: def _host_voto(text, host):
services.py:513: def detect_many(text):