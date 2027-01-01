#!/usr/bin/env python3
"""Generator karty HA (picture-elements na tle 1672x941) + podgladu HTML."""
import json, os, re, sys, yaml

W, H = 1672, 941
OUT = sys.argv[1]
PREVIEW = sys.argv[2]

E = dict(
    bt1='sensor.hydrolution_temperatura_zewnetrzna_bt1',
    bt12='sensor.hydrolution_zasilanie_z_pompy_bt12',
    bt3='sensor.hydrolution_powrot_do_pompy_bt3',
    s1='sensor.hydrolution_zadane_zasilanie_s1',
    bt25='sensor.hydrolution_zasilanie_zewn_bt25',
    bt71='sensor.hydrolution_powrot_zewn_bt71',
    bt7='sensor.hydrolution_cwu_gora_bt7',
    bt6='sensor.hydrolution_cwu_srodek_bt6',
    freq='sensor.hydrolution_sprezarka_czestotliwosc',
    gp12='sensor.hydrolution_pompa_ladujaca_predkosc',
    flow='sensor.hydrolution_przeplyw_bf1',
    fan='sensor.hydrolution_wentylator_stopien',
    eladd='sensor.hydrolution_grzalka_moc',
    prio='sensor.hydrolution_priorytet_pracy',
    defrost='sensor.hydrolution_odszranianie',
    cpr='binary_sensor.hydrolution_sprezarka_pracuje',
    hwmode='select.hydrolution_tryb_cwu',
    add='switch.hydrolution_grzalka_dozwolona',
    leg='switch.hydrolution_antylegionella_okresowe_podgrzewanie',
    curve='number.hydrolution_krzywa_grzewcza_numer',
    offset='number.hydrolution_przesuniecie_krzywej_grzewczej',
    minsup='number.hydrolution_min_temperatura_zasilania',
    maxsup='number.hydrolution_max_temperatura_zasilania',
    p1='number.hydrolution_wlasna_krzywa_p1_najzimniej',
    p2='number.hydrolution_wlasna_krzywa_p2',
    p3='number.hydrolution_wlasna_krzywa_p3',
    p4='number.hydrolution_wlasna_krzywa_p4',
    p5='number.hydrolution_wlasna_krzywa_p5',
    p6='number.hydrolution_wlasna_krzywa_p6',
    p7='number.hydrolution_wlasna_krzywa_p7_najcieplej',
    hwc_run='number.hydrolution_cyrkulacja_cwu_czas_pracy',
    hwc_still='number.hydrolution_cyrkulacja_cwu_czas_postoju',
    leg_int='number.hydrolution_antylegionella_co_ile_dni',
    leg_temp='number.hydrolution_antylegionella_temperatura_koncowa',
    n_start='number.hydrolution_harmonogram_nocny_start_godz',
    n_end='number.hydrolution_harmonogram_nocny_koniec_godz',
    hw_hour='number.hydrolution_harmonogram_cwu_godzina_podgrzania',
    pl_noc='schedule.hp_plan_obnizenie_co', pl_noc_en='input_boolean.hp_plan_noc',
    pl_cwu='schedule.hp_plan_tryb_cwu', pl_cwu_en='input_boolean.hp_plan_cwu',
    pl_cyrk='schedule.hp_plan_cyrkulacja_cwu', pl_cyrk_en='input_boolean.hp_plan_cyrk',
    pl_grz='schedule.hp_plan_grzalka', pl_grz_en='input_boolean.hp_plan_grz',
    pl_boost='schedule.hp_plan_podgrzanie_cwu', pl_boost_en='input_boolean.hp_plan_boost',
    sch_n='switch.hydrolution_harmonogram_nocny_aktywny',
    sch_hw='switch.hydrolution_harmonogram_cwu_aktywny',
    stop_lux='number.hydrolution_cwu_temp_stop_luksus',
    stop_norm='number.hydrolution_cwu_temp_stop_normalny',
    stop_eco='number.hydrolution_cwu_temp_stop_ekonomiczny',
    pwr='sensor.hp_moc_grzewcza',
    cop='sensor.hp_cop_chwilowy',
    e_day='sensor.hp_cieplo_dzis',
    e_co='sensor.hp_cieplo_co_dzis',
    e_cwu='sensor.hp_cieplo_cwu_dzis',
    e_month='sensor.hp_cieplo_miesiac',
    mode='sensor.hp_tryb_systemu',
    leg_days='sensor.hp_antylegionella_za_dni',
    leg_last='sensor.hp_antylegionella_ostatnio',
    t_all='sensor.hp_czas_pracy_dzis',
    t_co='sensor.hp_czas_pracy_co_dzis',
    t_cwu='sensor.hp_czas_pracy_cwu_dzis',
    starts='sensor.hp_starty_dzis',
    t_out_hist='sensor.hp_temperatura_zewnetrzna_bt1',
    auto_cyrk='input_boolean.hp_auto_cyrk',
    cyrk_wymus='input_datetime.hp_cyrk_wymus_do',  # v1.33: reczne wymuszenie cyrkulacji z karty (do kiedy)
    cyrk_wymus_min='input_number.hp_cyrk_wymus_min',  # v1.33: na ile minut
    esp_plan='text.hydrolution_plan_offline_parametry',  # v1.34: plan tygodnia w ESP v5.5 (parametry + data)
    esp_off='binary_sensor.hydrolution_plan_z_esp_steruje_brak_ha',  # v1.34: ESP steruje sam (brak HA)
    esp_cwu='text.hydrolution_plan_offline_cwu',  # v1.35: maski planu w ESP (znacznik "zapisany do ESP")
    esp_cyrk='text.hydrolution_plan_offline_cyrkulacja',
    esp_noc='text.hydrolution_plan_offline_noc',
    esp_grz='text.hydrolution_plan_offline_grzalka',
    cyrk_model='input_text.hp_cyrk_model',  # v1.35: model cyrkulacji z Nauki (karta -> HA)
    cyrk_obec='input_text.hp_cyrk_obecnosc',  # v1.35: okna z obecnosci (hex)
    cyrk_plan='input_text.hp_cyrk_plan',  # v1.35: plan cyrkulacji policzony w HA (hex)
    cyrk_plan_at='input_datetime.hp_cyrk_plan_przeliczony',
    cwu_plan='input_text.hp_cwu_plan',  # v1.39: automatyczny plan CWU z Nauki (karta -> HA -> ESP)
    esp_stat='input_text.hp_esp_plan_status',  # v1.39: wynik sprawdzenia planu w ESP
    prad='sensor.hp_moc_elektryczna_wybrana',  # v1.37: karta podstawia encje mocy wybrana w Nauce (W/kW), inaczej ten czujnik pakietu
    prad_dzis='sensor.hp_prad_dzis',  # v1.37: prad dzis kWh (pakiet)
    kwh_sel='input_text.hp_energia_kwh_encja',  # v1.38: wybrany licznik kWh (Nauka)
    wstali='input_datetime.hp_wstalismy',
    aktyw='binary_sensor.hp_aktywnosc_w_domu',
    auto_cwu='input_boolean.hp_auto_cwu',
    g12='input_text.hp_g12_strefy',
    g12_we='input_boolean.hp_g12_weekend_tani',
    g12_tania='binary_sensor.hp_g12_tania_strefa',
    g12_do='sensor.hp_g12_do_taniej',
    cwu_wait='input_number.hp_cwu_czekaj_min',
    cpr_cwu='binary_sensor.hp_sprezarka_cwu',
    opmode='select.hydrolution_tryb_pracy',
    heat_ok='switch.hydrolution_ogrzewanie_dozwolone',
    hw_prod='switch.hydrolution_produkcja_cwu',
    cwu_boost='input_text.hp_cwu_boost',
    dom='sensor.hp_dom_salon',  # v1.30: temp. w domu = czujnik salonu ze Zrodel nauki (karta podstawia sama; mozna nadpisac w entities: dom)
    cwu_lux_max='input_number.hp_cwu_lux_max',
    cwu_tania='input_select.hp_cwu_tryb_tania',  # v1.31: tryb CWU w taniej strefie (automatyzacja CWU)
    cwu_poza='input_select.hp_cwu_tryb_poza',  # v1.31: tryb CWU w drogiej strefie
    cwu_lux_on='input_boolean.hp_cwu_lux_tania',  # v1.31: luksus jednorazowy w taniej (domyslnie wyl.)
    tmp_lux='select.hydrolution_podgrzanie_cwu_jednorazowe',
    # v1.51: rekuperacja (ESP Compit Nano One, prefiks nano_one jak w karcie compit-nano-one-ha); inny prefiks -> nadpisz w entities:
    reku_t='sensor.nano_one_temperatura_pokojowa',
    reku_co2='sensor.nano_one_co2',
    reku_rh='sensor.nano_one_wilgotnosc',
    # v1.53: awaria pradu (pakiet 1.53 + EMS: datalogger ecobss; ESP v5.9). Inny prefiks EMS -> nadpisz w entities: (pakiet ma ecobss na sztywno)
    aw_wl='input_boolean.hp_awaria_wl',
    aw_tn='input_boolean.hp_awaria_bez_taniej',
    aw_stan='input_text.hp_awaria_stan',
    aw_info='input_text.hp_awaria_info',
    aw_zapis='input_text.hp_awaria_zapis',
    aw_siec='binary_sensor.hp_awaria_pradu_siec',
    aw_v1='sensor.ecobss_siec_napiecie_l1',
    aw_v2='sensor.ecobss_siec_napiecie_l2',
    aw_v3='sensor.ecobss_siec_napiecie_l3',
    aw_fal='sensor.ecobss_falownik_stan_pracy',
    esp_aw='switch.hydrolution_awaria_pradu_z_ha',
    # v1.54: encje awarii wybierane na karcie (puste = aw_v1..3 / aw_fal / ems_g12_tania_strefa), prog i opoznienie
    aw_nap='input_text.hp_awaria_napiecia',
    aw_falc='input_text.hp_awaria_falownik',
    aw_tan='input_text.hp_awaria_tania',
    aw_prog='input_number.hp_awaria_prog',
    aw_opo='input_number.hp_awaria_opoznienie',
    aw_tania='binary_sensor.hp_awaria_tania_strefa',
    aw_tan_def='binary_sensor.ems_g12_tania_strefa',
    aw_akc='input_text.hp_awaria_akcje',  # v1.54: co blokowac w awarii (encja=wartosc;...)
    # v1.62: kabel grzejny pod pompa (pakiet 1.62, automatyzacja hp_kabel_grzejny); encje kabla w input_text.hp_kabel_encja
    kb_wl='input_boolean.hp_kabel_wl',
    kb_enc='input_text.hp_kabel_encja',
    kb_faza='input_select.hp_kabel_faza',
    kb_od='input_datetime.hp_kabel_faza_od',
    kb_prog='input_number.hp_kabel_prog',
    kb_grz='input_number.hp_kabel_grzanie',
    kb_prz='input_number.hp_kabel_przerwa',
    # v1.65: wlasny tryb Urlop (pakiet 1.65, automatyzacja hp_urlop)
    ur_wl='input_boolean.hp_urlop_wl',
    ur_faza='input_select.hp_urlop_faza',
    ur_od='input_datetime.hp_urlop_od',
    ur_do='input_datetime.hp_urlop_do',
    ur_grz='input_datetime.hp_urlop_grzanie_od',
    ur_temp='input_number.hp_urlop_temp',
    ur_baza='input_number.hp_urlop_baza',
    ur_zapis='input_text.hp_urlop_zapis',
    ur_info='input_text.hp_urlop_info',
)

# cyrkulacja CWU "wlaczona" = nie jest w stanie praca 1 min / postoj 60 min (brak rejestru wl/wyl w SMO40)
HWC = "!((n(@hwc_run)||0)<=1&&(n(@hwc_still)||0)>=60)"
# podlogowka krazy, gdy bufor (BT25) cieplejszy od powrotu (BT71) albo trwa ogrzewanie CO (niezaleznie od priorytetu pracy)
DIST = "((n(@bt25)!==null&&n(@bt71)!==null&&n(@bt25)-n(@bt71)>0.4)||st(@prio)==='Ogrzewanie')"

FONT = "'Segoe UI', Roboto, 'Noto Sans', 'Open Sans', sans-serif"

# --- wspolne pomocniki JS (wklejane na poczatek kazdego szablonu) ---
HELP = (
    "const st=e=>states[e]?states[e].state:undefined;"
    "const n=e=>{const v=parseFloat(st(e));return isNaN(v)?null:v};"
    "const f=(e,d=1)=>{const v=n(e);return v===null?'–':v.toFixed(d)};"
    "const u=v=>'calc(var(--u)*'+v+')';"
    "const F=(s,w,c)=>'font-size:'+u(s)+';font-weight:'+(w||400)+';color:'+(c||'#eef2f6')+';';"
    "const B=(x,y,h,c,t)=>'<div style=\"position:absolute;left:'+u(x-OX)+';top:'+u(y-OY)+';transform:'+t+';white-space:nowrap;'+(c||'')+'\">'+h+'</div>';"
    "const P=(x,y,h,c)=>B(x,y,h,c,'translateY(-50%)');"
    "const R=(x,y,h,c)=>B(x,y,h,c,'translate(-100%,-50%)');"
    "const C=(x,y,h,c)=>B(x,y,h,c,'translate(-50%,-50%)');"
    "const I=(i,s,c)=>'<ha-icon icon=\"'+i+'\" style=\"display:block;color:'+(c||'#eef2f6')+';--mdc-icon-size:'+u(s)+';width:'+u(s)+';height:'+u(s)+'\"></ha-icon>';"
    "const dur=h=>{if(h===null)return'–';let m=Math.round(h*60);return m>=60?Math.floor(m/60)+' h '+(m%60)+' min':m+' min'};"
    "const hh=e=>{const v=n(e);return v===null?'--:--':String(((Math.round(v)%24)+24)%24).padStart(2,'0')+':00'};"
)

def js(body, ox, oy):
    """Podstawia @klucz -> 'entity_id' i dokleja pomocniki."""
    body = re.sub(r'@(\w+)', lambda m: "'" + E[m.group(1)] + "'", body)
    parts = [p for p in HELP.split(';const ') if p]
    defs = {}
    for p in parts:
        p = p[6:] if p.startswith('const ') else p
        defs[p.split('=', 1)[0]] = 'const ' + p.rstrip(';') + ';'
    deps = {'f': ['n'], 'n': ['st'], 'hh': ['n'], 'F': ['u'], 'I': ['u'], 'B': ['u'], 'P': ['B'], 'R': ['B'], 'C': ['B']}
    need = set()
    def add(k):
        if k in need: return
        need.add(k)
        for d in deps.get(k, []): add(d)
    for k in defs:
        if re.search(r'(?<![\w.])' + re.escape(k) + r'\(', body): add(k)
    helpers = ''.join(defs[k] for k in defs if k in need)
    head = ('const OX=%d,OY=%d;' % (ox, oy)) if 'B' in need else ''
    return "[[[\n%s%s\n%s\n]]]" % (head, helpers, body.strip())

def pos(x, y, w, h):
    return {'left': '%.3f%%' % (x / W * 100), 'top': '%.3f%%' % (y / H * 100),
            'width': '%.3f%%' % (w / W * 100), 'height': '%.3f%%' % (h / H * 100),
            'transform': 'none'}

ELEMENTS = []   # (dict yaml, preview info)
JSTAP = {}

def el(x, y, w, h, body, entity=None, tap=None, template='hp', jstap=None, at=None):
    d = {'type': 'custom:button-card', 'template': template}
    if entity:
        d['entity'] = E.get(entity, entity)
    if tap:
        d['tap_action'] = tap
    d['custom_fields'] = {'c': js(body, x, y)}
    d['style'] = pos(x, y, w, h)
    if jstap:
        JSTAP[id(d)] = jstap      # akcja tylko dla karty JS (YAML zostaje przy tap_action)
    if at is None:
        ELEMENTS.append(d)
    else:
        ELEMENTS.insert(at, d)

def glass(extra=''):
    return "'<div class=\"g\" style=\"%s\"></div>'" % extra

def more(entity):
    return {'action': 'more-info', 'entity': E[entity]}

# ====================== NAGLOWEK ======================
# logo (3 romby) jako SVG
import math
def logo_svg():
    L, s = 30.0, 30.0 / math.sqrt(3) / 2 * 1.0
    base = [(0, 0), (8.66, -15), (0, -30), (-8.66, -15)]
    polys = []
    for ang in (0, 120, 240):
        a = math.radians(ang)
        pts = [(px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a)) for px, py in base]
        polys.append(' '.join('%.2f,%.2f' % (px + 32, py + 32) for px, py in pts))
    return ('<svg viewBox="6 2 52 45" style="width:100%;height:100%;filter:drop-shadow(0 2px 3px rgba(0,0,0,.5))">'
            + ''.join('<polygon points="%s" fill="#e60012"/>' % p for p in polys) + '</svg>')

LOGO = logo_svg()
el(25, 50, 560, 62, """
return '<div style="position:absolute;left:'+u(3)+';top:'+u(3)+';width:'+u(62)+';height:'+u(55)+'">%s</div>'
 + P(100,69,'MHI Hydrolution 9 kW',F(33,700,'#ffffff')+'letter-spacing:.2px;text-shadow:0 2px 6px rgba(0,0,0,.6)')
 + P(103,98,'Obieg grzewczy CO &nbsp;•&nbsp; Ciepła woda użytkowa CWU &nbsp;•&nbsp; Cyrkulacja',F(16,400,'#cfd6de')+'text-shadow:0 1px 4px rgba(0,0,0,.7)');
""" % LOGO.replace("'", "\\'"))

# ====================== KAFLE KPI ======================
def kpi(x, w, icon, icol, label, value_js, vcol="'#ffffff'", ent=None, sub=None):
    # v1.38: wezsze kafle (7 w rzedzie): ikona 28 px, tekst od x+46; sub = maly dopisek pod wartoscia (JS)
    el(x, 118, w, 61, """
const val=%s; const vc=%s; const sub=%s;
return %s + P(%d,148,I('%s',24,'%s')) + P(%d,133,'%s',F(12,400,'#d9e0e7')) + P(%d,155,val,F(18,600,vc)) + (sub?P(%d,172,sub,F(9.5,400,'#aab4bf')):'');
""" % (value_js, vcol, sub or "''", glass(), x + 10, icon, icol, x + 40, label, x + 40, x + 40), tap=more(ent) if ent else None,
       template='hp_hit' if ent else 'hp')

kpi(15, 156, 'mdi:power', '#7ee04a', 'Tryb pracy',
    "(()=>{if(st(@defrost)==='Aktywne')return'Odszranianie';const p=st(@prio);return p==='Wylaczona'?'Postój':(p||'–')})()",
    "(()=>{const p=st(@prio);return st(@defrost)==='Aktywne'?'#81d4fa':p==='Ogrzewanie'?'#7ee04a':p==='CWU'?'#29b6f6':'#b0bac5'})()",
    'prio')
kpi(177, 130, 'mdi:flash', '#ffc21a', 'Moc grzewcza', "f(@pwr,2)+' kW'", ent='pwr')
# v1.38: moc elektryczna (encja mocy z Nauki albo szacunek pakietu) i prad dzis (licznik od polnocy albo calka) w gornym rzedzie
kpi(313, 130, 'mdi:transmission-tower', '#ffc21a', 'Moc elektr.',
    "(()=>{const s=states[@prad];if(!s||s.state==='unknown'||s.state==='unavailable')return'–';let v=parseFloat(s.state);const u=(s.attributes&&s.attributes.unit_of_measurement)||'';if(u==='W')v=v/1000;return isNaN(v)?s.state:v.toFixed(2)+' kW'})()",
    ent='prad', sub="(/hp_moc_elektryczna/.test(@prad)?'szacunek pakietu':'')")
kpi(449, 112, 'mdi:leaf', '#7ee04a', 'COP (chwil.)', "f(@cop,2)", ent='cop')
kpi(567, 132, 'mdi:chart-bar', '#ffa31a', 'Ciepło dziś', "f(@e_day,1)+' kWh'", ent='e_day')
kpi(705, 136, 'mdi:meter-electric-outline', '#ffc21a', 'Prąd dziś',
    "(()=>{const s=states[@prad_dzis];if(!s||s.state==='unknown'||s.state==='unavailable')return'–';const v=parseFloat(s.state);return isNaN(v)?s.state:v.toFixed(1)+' kWh'})()",
    ent='prad_dzis', sub="((st(@kwh_sel)||'').startsWith('sensor.')?'':'z mocy w czasie')")
kpi(847, 126, 'mdi:water-outline', '#29b6f6', 'CWU dziś', "f(@e_cwu,1)+' kWh'", ent='e_cwu')

# ====================== SCENA ======================
# BT1
el(143, 220, 161, 63, """
return %s + P(156,252,I('mdi:thermometer',36,'#29b6f6'))
 + P(196,236,f(@bt1)+' °C',F(22,600,'#fff'))
 + P(196,255,'Temperatura',F(13,400,'#dfe5ec')) + P(196,270,'zewnętrzna (BT1)',F(13,400,'#dfe5ec'));
""" % glass(), template='hp_hit', tap=more('bt1'))

# etykiety temperatur na rurach
def pill(x, y, w, h, ent, sub, hot):
    bg = ("linear-gradient(180deg,rgba(150,28,20,.92),rgba(95,16,12,.92));border:1px solid rgba(255,96,72,.75);box-shadow:0 0 calc(var(--u)*10) rgba(255,60,40,.35)"
          if hot else
          "linear-gradient(180deg,rgba(16,52,100,.92),rgba(9,32,66,.92));border:1px solid rgba(80,170,255,.75);box-shadow:0 0 calc(var(--u)*10) rgba(40,140,255,.35)")
    el(x, y, w, h, """
return '<div class="g" style="background:%s;border-radius:'+u(6)+'"></div>'
 + C(%d,%d,f(@%s)+' °C',F(17,600,'#fff')) + C(%d,%d,'%s',F(11.5,400,'#e9eef3'));
""" % (bg, x + w / 2, y + 14, ent, x + w / 2, y + h - 10, sub), template='hp_hit', tap=more(ent))

pill(829, 183, 98, 38, 'bt7', 'CWU góra (BT7)', True)  # v1.38: nizej, pod kaflami gornego rzedu
pill(829, 229, 102, 40, 'bt6', 'CWU środek (BT6)', False)
pill(585, 317, 98, 40, 'bt12', 'Zasilanie (BT12)', True)
pill(548, 456, 112, 40, 'bt3', 'Powrót (BT3)', False)
pill(1066, 379, 120, 40, 'bt25', 'Zasilanie CO (BT25)', True)
pill(1058, 451, 106, 40, 'bt71', 'Powrót CO (BT71)', False)

# zawor 3-drogowy
el(677, 398, 100, 42, """
const p=st(@prio); const co=p==='Ogrzewanie', cw=p==='CWU';
return %s + C(727,410,'Zawór 3-drogowy',F(13.5,400,'#eef2f6'))
 + C(727,428,'<span style="'+(co?'color:#7ee04a;font-weight:700':'')+'">CO</span> / <span style="'+(cw?'color:#29b6f6;font-weight:700':'')+'">CWU</span>',F(13.5,400,'#eef2f6'));
""" % glass(), template='hp_hit', tap=more('prio'))

# ekran jednostki wewnetrznej + zasilanie
el(437, 318, 66, 42, """
return C(470,339,f(@bt12)+'°C',F(12,500,'#e8f4ff')+'text-shadow:0 0 4px rgba(120,190,255,.6)');
""")
el(458, 372, 26, 26, """
const on=st(@cpr)==='on';
return C(471,385,I('mdi:power',24,on?'#57e04a':'#7d8894'),on?'filter:drop-shadow(0 0 4px #57e04a)':'');
""", template='hp_hit', tap=more('cpr'))

# zbiornik CWU: napis + pierscien
el(1003, 126, 90, 48, """
return P(1007,151,I('mdi:water-outline',24,'#29b6f6'))
 + P(1034,141,'CWU',F(17,700,'#fff')+'text-shadow:0 1px 4px rgba(0,0,0,.8)')
 + P(1035,159,'300 l',F(14,500,'#fff')+'text-shadow:0 1px 4px rgba(0,0,0,.8)');
""")
el(993, 183, 100, 100, """
const t=n(@bt7); const m=st(@hwmode);
const tg=n(m==='Luksus'?@stop_lux:m==='Ekonomiczny'?@stop_eco:@stop_norm);
const fr=(t!==null&&tg)?Math.max(0,Math.min(1,t/tg)):0;
const r=40, c=2*Math.PI*r, a=c*fr;
return '<svg viewBox="0 0 100 100" style="position:absolute;inset:0;width:100%;height:100%">'
 + '<circle cx="50" cy="50" r="49" fill="rgba(18,22,28,.92)"/>'
 + '<circle cx="50" cy="50" r="'+r+'" fill="none" stroke="#1e88e5" stroke-width="9"/>'
 + '<circle cx="50" cy="50" r="'+r+'" fill="none" stroke="#ff9100" stroke-width="9" stroke-dasharray="'+a+' '+c+'" transform="rotate(-90 50 50)" style="filter:drop-shadow(0 0 3px rgba(255,145,0,.7))"/>'
 + '</svg>'
 + C(1043,229,f(@bt7)+' °C',F(16.5,700,'#fff')) + C(1043,247,'('+(tg===null?'–':tg.toFixed(1))+' °C)',F(11,400,'#d5dce4'));
""", template='hp_hit', tap=more('hwmode'))

# cyrkulacja CWU (dymek)
el(1163, 83, 141, 122, """
return '<div class="g" style="bottom:'+u(9)+'"></div>'
 + '<div style="position:absolute;left:'+u(45)+';bottom:'+u(1)+';width:0;height:0;border-left:'+u(8)+' solid transparent;border-right:'+u(8)+' solid transparent;border-top:'+u(9)+' solid rgba(30,35,44,.9)"></div>'
 + C(1233,96,'Cyrkulacja CWU',F(15.5,600,'#fff'))
 + (()=>{const on=!((n(@hwc_run)||0)<=1&&(n(@hwc_still)||0)>=60);const c=on?'#7ee04a':'#9aa4af';return P(1179,118,I(on?'mdi:record-circle-outline':'mdi:circle-off-outline',17,c)) + P(1201,118,on?'Włączona':'Wyłączona',F(14,500,c));})()
 + '<div style="position:absolute;left:'+u(10)+';right:'+u(10)+';top:'+u(48)+';border-top:1px solid rgba(255,255,255,.12)"></div>'
 + P(1181,144,'Praca: &nbsp;'+f(@hwc_run,0)+' min',F(13.5,400,'#e3e8ee'))
 + P(1181,163,'Postój: &nbsp;'+f(@hwc_still,0)+' min',F(13.5,400,'#e3e8ee'))
 + P(1181,182,'Przepływ: &nbsp;'+f(@flow,1)+' l/min',F(13.5,400,'#e3e8ee'));
""", template='hp_hit', tap=more('hwc_run'))

# napis bufora + gradient
el(906, 428, 140, 92, """
return '<div style="position:absolute;inset:0;border-radius:'+u(4)+';background:linear-gradient(180deg,rgba(229,57,53,0) 0%,rgba(229,57,53,.38) 30%,rgba(30,136,229,.42) 100%);filter:blur(1px)"></div>';
""")
el(925, 383, 112, 105, """
return C(981,397,'Bufor CO',F(16,600,'#fff')+'text-shadow:0 1px 4px rgba(0,0,0,.8)')
 + C(981,416,'200 l',F(15,500,'#fff')+'text-shadow:0 1px 4px rgba(0,0,0,.8)')
 + C(981,465,f(@bt25)+' °C',F(23,700,'#fff')+'text-shadow:0 2px 6px rgba(0,0,0,.8)');
""", template='hp_hit', tap=more('bt25'))

# rozdzielacz
el(1320, 348, 208, 44, """
return %s + C(1424,360,'Rozdzielacz',F(16.5,700,'#fff')) + C(1424,380,'Ogrzewanie podłogowe',F(14,400,'#e3e8ee'));
""" % glass())

# v1.30: temperatura w domu (czujnik salonu ze Zrodel nauki) obok rozdzielacza
el(1536, 348, 124, 44, """
return '<div class="g" style="background:linear-gradient(180deg,rgba(32,58,36,.92),rgba(18,36,22,.92));border:1px solid rgba(120,220,130,.7);box-shadow:0 0 calc(var(--u)*10) rgba(80,200,100,.3);border-radius:'+u(6)+'"></div>'
 + C(1598,362,f(@dom)+' °C',F(17,600,'#fff')) + C(1598,382,'W domu (salon)',F(11.5,400,'#e9eef3'));
""", template='hp_hit', tap=more('dom'))

# v1.51: rekuperacja (karta compit-nano-one-ha) pod temperatura w domu: temp. pokoju, CO2, wilgotnosc; bez encji reku kafel pusty
el(1536, 398, 124, 62, """
if(st(@reku_t)===undefined&&st(@reku_co2)===undefined&&st(@reku_rh)===undefined)return '';
return '<div class="g" style="background:linear-gradient(180deg,rgba(22,44,64,.92),rgba(12,26,40,.92));border:1px solid rgba(90,180,240,.7);box-shadow:0 0 calc(var(--u)*10) rgba(60,160,230,.3);border-radius:'+u(6)+'"></div>'
 + C(1598,411,'Reku '+f(@reku_t)+' °C',F(14,600,'#fff')) + C(1598,429,'CO₂ '+f(@reku_co2,0)+' ppm',F(11.5,400,'#e9eef3')) + C(1598,446,'Wilgotność '+f(@reku_rh,0)+' %',F(11.5,400,'#e9eef3'));
""", template='hp_hit', tap=more('reku_t'))

# pompy (wskaznik pracy)
def pump(cx, cy, cond, ent, jstap=None, sc=1):
    # v1.35: sc = skala (pompka cyrkulacji 2x wieksza)
    r = 16 * sc
    el(cx - r, cy - r, 2 * r, 2 * r, """
const on=%s;
return '<div style="position:absolute;inset:0;border-radius:50%%;background:radial-gradient(circle,#1d2229 55%%,#0f1216 100%%);border:%dpx solid '+(on?'#43d343':'#59626d')+';box-shadow:'+(on?'0 0 '+u(%d)+' rgba(67,211,67,.7)':'none')+'"></div>'
 + C(%d,%d,I('mdi:play',%d,on?'#43d343':'#7d8894'));
""" % (cond, 2 if sc == 1 else 3, 8 * sc, cx + sc, cy, 22 * sc), template='hp_hit', tap=more(ent), jstap=jstap)

pump(857, 491, "(n(@gp12)||0)>0", 'gp12')
pump(1187, 493, DIST, 'prio')
pump(1197, 236, "!((n(@hwc_run)||0)<=1&&(n(@hwc_still)||0)>=60)", 'hwc_run', jstap={'a': 'hwc', 'rd': 1}, sc=2)

# strzalki przeplywu: zastapione animowanymi paskami (FLOW na dole pliku)

# ====================== TRYB SYSTEMU ======================
el(1322, 55, 338, 118, """
return %s + P(1338,74,I('mdi:clock-outline',22,'#fff')) + P(1373,73,'Tryb systemu',F(17,600,'#fff'))
 + '<div style="position:absolute;left:'+u(10)+';right:'+u(10)+';top:'+u(37)+';border-top:1px solid rgba(255,255,255,.1)"></div>';
""" % glass())

# v1.59: 5 przyciskow - doszedl "Luksus" (miedzy CWU a Urlop) = jednorazowy Luksus CWU (podgrzanie jednorazowe pompy,
#        konczy sie samo po dojsciu do temp. stop Luksus, tryb pracy i CO bez zmian). Swieci, gdy podgrzanie jednorazowe trwa,
#        a nie jest to luksus z przycisku CWU (hp_cwu_boost pusty).
for (bx, bw, name, icon, script) in [(1335, 60, 'Auto', 'mdi:alpha-a-circle-outline', 'hp_tryb_auto'),
                                     (1399, 60, 'CO', 'mdi:thermometer-lines', 'hp_tryb_co'),
                                     (1463, 60, 'CWU', 'mdi:water-outline', 'hp_tryb_cwu'),
                                     (1527, 60, 'Luksus', 'mdi:water-thermometer', 'hp_tryb_luksus'),
                                     (1591, 61, 'Urlop', 'mdi:briefcase-outline', 'hp_tryb_urlop')]:
    act = ("(()=>{const t=st(@tmp_lux),b=st(@cwu_boost);return !!t&&!['Wylaczone','unknown','unavailable'].includes(t)&&(!b||['unknown','unavailable'].includes(b))})()"
           if name == 'Luksus' else "st(@mode)==='%s'" % name)
    el(bx, 98, bw, 62, """
const a=%s;
// v1.35: zielony = HA/pompa potwierdzila ten tryb (sensor.hp_tryb_systemu); fioletowy (karta JS) = kliknieto, czeka na potwierdzenie
return '<div class="g" style="border-radius:'+u(7)+';'+(a?'background:linear-gradient(180deg,#34b84f,#1d7f33);border:1px solid #8ee69c;box-shadow:0 0 '+u(12)+' rgba(67,211,67,.6)':'background:rgba(48,54,64,.8)')+'"></div>'
 + C(%d,117,I('%s',24,'#fff')) + C(%d,143,'%s',F(15,a?600:400,'#fff'));
""" % (act, bx + bw / 2, icon, bx + bw / 2, name), template='hp_hit',
       tap={'action': 'call-service', 'service': 'script.turn_on', 'target': {'entity_id': 'script.' + script}},
       jstap={'a': 'lux', 's': script} if name == 'Luksus' else {'a': 'urlop'} if name == 'Urlop' else {'a': 'mode', 's': script, 'v': name})
    if name == 'Luksus':
        ELEMENTS[-1]['_xkeys'] = ['cwu_boost']   # odswiez tez przy zmianie hp_cwu_boost (input_text nie wchodzi do keys sam)

# v1.64: napis w naglowku "Tryb systemu", gdy pompa ma wlaczony chwilowy luksus (48132 != Wylaczone), bez wzgledu na to, kto go wlaczyl
# v1.65: tu tez stan urlopu (plan / do kiedy / dogrzewanie / woda) i ostrzezenie, gdy pompa grzeje CWU mimo urlopu
el(1490, 58, 166, 32, """
const f=st(@ur_faza), d=k=>{const m=/^\\d+-(\\d+)-(\\d+) (\\d+:\\d+)/.exec(st(k)||'');return m?(+m[2])+'.'+m[1]+' '+m[3]:'';};
if(['urlop','dogrzewanie'].includes(f)&&st(@prio)==='CWU')return R(1650,73,'Uwaga: grzeje wodę!',F(14,600,'#ffb300'));
if(f==='urlop')return R(1650,73,'Urlop do '+d(@ur_do),F(14,600,'#7ee04a'));
if(f==='dogrzewanie')return R(1650,73,'Urlop: nagrzewa dom',F(14,600,'#7ee04a'));
if(f==='woda')return R(1650,73,'Urlop: dom i woda',F(14,600,'#7ee04a'));
const t=st(@tmp_lux);
if(t&&!['Wylaczone','unknown','unavailable'].includes(t))return R(1650,73,'Luksus włączony',F(14,600,'#7ee04a'));
return f==='plan'?R(1650,73,'Urlop od '+d(@ur_od),F(14,600,'#6ec1ff')):'';
""")
ELEMENTS[-1]['_xkeys'] = ['ur_faza', 'ur_od', 'ur_do']

# lista statusow
ROWS = [('mdi:layers-outline', '#29b6f6', 'Priorytet pracy',
         "(()=>{const p=st(@prio);return p==='Ogrzewanie'?'CO':p==='Wylaczona'?'Postój':(p||'–')})()", 'prio'),
        ('mdi:water-outline', '#29b6f6', 'Tryb CWU', "st(@hwmode)||'–'", 'hwmode'),
        ('mdi:flash', '#ffc21a', 'Grzałka elektryczna',
         "(()=>{const p=n(@eladd)||0;if(p>0)return'Pracuje '+p.toFixed(1)+' kW';return st(@add)==='on'?'Dozwolona':'Wyłączona'})()", 'add'),
        ('mdi:shield-check-outline', '#7ee04a', 'Antylegionella',
         "(()=>{if(st(@leg)!=='on')return'Wyłączona';const d=n(@leg_days);return d===null?'Włączona':(d===0?'Dziś':'Za '+d.toFixed(0)+' dni')})()", 'leg')]
body = "return %s" % glass()
for i, (ic, col, lab, vjs, ent) in enumerate(ROWS):
    y = 198 + i * 32
    body += "\n + P(1343,%d,I('%s',21,'%s')) + P(1381,%d,'%s',F(15,400,'#e9eef3')) + R(1630,%d,%s,F(14.5,400,'#e9eef3')) + P(1633,%d,I('mdi:chevron-right',18,'#cfd6de'))" % (y, ic, col, y, lab, y, vjs, y)
    if i < 3:
        body += "\n + '<div style=\"position:absolute;left:%s;right:%s;top:%s;border-top:1px solid rgba(255,255,255,.08)\"></div>'" % ("'+u(10)+'", "'+u(10)+'", "'+u(%d)+'" % (y + 16 - 182))
el(1325, 182, 335, 133, body + ";")
ROWJS = {'hwmode': {'a': 'sel', 'k': 'hwmode', 'l': 'Tryb CWU'},
         'prio': {'a': 'prio'},
         'add': {'a': 'sw', 'k': 'add', 'l': 'Grzałka elektryczna'},
         'leg': {'a': 'sw', 'k': 'leg', 'l': 'Antylegionella (okresowe podgrzewanie)'}}
for i, r in enumerate(ROWS):
    el(1325, 182 + i * 32 + 1, 335, 32, "return '';", template='hp_hit', tap=more(r[4]), jstap=ROWJS.get(r[4]))

# ====================== PANEL: KRZYWA GRZEWCZA ======================
el(8, 563, 505, 362, """
const T=[-30,-20,-10,0,10,20,30];
const pk=[@p1,@p2,@p3,@p4,@p5,@p6,@p7];
const off=n(@offset)||0;
const pv=pk.map(e=>n(e));
const ok=pv.every(v=>v!==null);
const ys=ok?pv.map(v=>v+off):[];
const all=ys.concat([n(@s1)].filter(v=>v!==null));
let lo=20, hi=60; if(all.length){lo=Math.min(20,Math.floor((Math.min(...all)-2)/10)*10);hi=Math.max(60,Math.ceil((Math.max(...all)+2)/10)*10);}
const X0=52,X1=482,Y0=55,Y1=141;
const sx=t=>X0+(30-t)/60*(X1-X0), sy=v=>Y1-(v-lo)/(hi-lo)*(Y1-Y0);
let g='';
for(let t=-30;t<=30;t+=5) g+='<line x1="'+sx(t)+'" y1="'+Y0+'" x2="'+sx(t)+'" y2="'+Y1+'" stroke="rgba(255,255,255,.08)"/>';
for(let v=lo;v<=hi;v+=10){g+='<line x1="'+X0+'" y1="'+sy(v)+'" x2="'+X1+'" y2="'+sy(v)+'" stroke="rgba(255,255,255,.08)"/>'+'<text x="'+(X0-6)+'" y="'+(sy(v)+4)+'" text-anchor="end">'+v+' °C</text>';}
for(let t=-30;t<=30;t+=10) g+='<text x="'+sx(t)+'" y="'+(Y1+16)+'" text-anchor="middle">'+t+' °C</text>';
let line='';
if(ok){line='<polyline points="'+T.map((t,i)=>sx(t)+','+sy(ys[i])).join(' ')+'" fill="none" stroke="#29b6f6" stroke-width="2.6" stroke-linejoin="round" style="filter:drop-shadow(0 0 3px rgba(41,182,246,.8))"/>'
 + T.map((t,i)=>'<circle cx="'+sx(t)+'" cy="'+sy(ys[i])+'" r="2.6" fill="#29b6f6"/>').join('');}
const ox=n(@bt1), oy=n(@s1);
let dot='';
if(ox!==null&&oy!==null){const cx=sx(Math.max(-30,Math.min(30,ox)));const cy=sy(oy), wv=n(@bt25), W2=176, H2=40;
 const lx=cx+12+W2<=X1?cx+12:cx-12-W2, ly=Math.max(Y0-8,Math.min(Y1-H2+6,cy-H2/2));
 const tip='Powietrze (BT1): '+ox.toFixed(1)+' °C · zadana woda (S1): '+oy.toFixed(1)+' °C'+(wv!==null?' · zasilanie CO (BT25): '+wv.toFixed(1)+' °C':'');
 dot='<rect x="'+lx+'" y="'+ly+'" width="'+W2+'" height="'+H2+'" rx="5" fill="rgba(20,24,30,.88)" stroke="rgba(255,179,0,.7)"/>'
  + '<text x="'+(lx+8)+'" y="'+(ly+16)+'" font-size="12" fill="#ffe0a0">Powietrze '+ox.toFixed(1)+' °C → woda '+oy.toFixed(1)+' °C</text>'
  + '<text x="'+(lx+8)+'" y="'+(ly+32)+'" font-size="11.5" fill="#dfe5ec">zasilanie CO (BT25): '+(wv!==null?wv.toFixed(1)+' °C':'–')+'</text>'
  + '<circle cx="'+cx+'" cy="'+cy+'" r="6.5" fill="#ffb300" stroke="#ffe082" stroke-width="1.5" style="filter:drop-shadow(0 0 4px rgba(255,179,0,.9))"><title>'+tip+'</title></circle>';}
const leg='<line x1="160" y1="44" x2="186" y2="44" stroke="#29b6f6" stroke-width="2.6"/><circle cx="173" cy="44" r="3.5" fill="#29b6f6"/><text x="192" y="48" font-size="12.5" fill="#e3e8ee">Krzywa (P1–P7'+(off?(off>0?' +':' ')+off:'')+')</text>'
 + '<line x1="318" y1="44" x2="344" y2="44" stroke="#ffb300" stroke-width="2.6"/><circle cx="331" cy="44" r="3.5" fill="#ffb300"/><text x="350" y="48" font-size="12.5" fill="#e3e8ee">Zadane teraz (S1)</text>';
const svg='<svg viewBox="0 0 505 362" style="position:absolute;inset:0;width:100%;height:100%;font-family:inherit"><g font-size="12" fill="#dfe5ec">'+g+'</g>'+leg+line+dot+'</svg>';
return GLASS + P(28,578,'Krzywa grzewcza (CO)',F(17.5,600,'#fff'))
 + '<div style="position:absolute;left:'+u(12)+';right:'+u(12)+';top:'+u(31)+';border-top:1px solid rgba(255,255,255,.1)"></div>'
 + svg;
""".replace('GLASS', glass()))

# kafle nastaw
def numtile(x, w, label, ent, fmt):
    el(x, 740, w, 58, """
return '<div class="g" style="background:rgba(30,35,43,.85);border-radius:'+u(8)+'"></div>'
 + C(%d,753,'%s',F(14,400,'#e3e8ee'))
 + '<div style="position:absolute;left:'+u(10)+';right:'+u(10)+';top:'+u(26)+';height:'+u(26)+';border-radius:'+u(13)+';background:rgba(62,70,82,.75);border:1px solid rgba(255,255,255,.08)"></div>'
 + P(%d,779,I('mdi:chevron-left',18,'#dfe5ec')) + C(%d,779,%s,F(16.5,600,'#fff')) + R(%d,779,I('mdi:chevron-right',18,'#dfe5ec'));
""" % (x + w / 2, label, x + 14, x + w / 2, fmt, x + w - 14))
    el(x + 42, 762, w - 84, 34, "return '';", template='hp_hit', tap=more(ent), jstap={'a': 'num', 'k': ent, 'l': label, 'r': [x, 740, w, 58]})
    for side, dx in (('-', 6), ('+', w - 42)):
        el(x + dx, 765, 36, 28, "return '';", template='hp_hit',
           tap={'action': 'call-service', 'service': 'number.set_value',
                'data': {'entity_id': E[ent],
                         'value': "[[[ const s=states['%s']; const v=Number(s.state)%s1; return Math.min(Number(s.attributes.max),Math.max(Number(s.attributes.min),v)); ]]]" % (E[ent], side)}})

numtile(18, 127, 'Numer krzywej', 'curve', "f(@curve,0)")
numtile(152, 115, 'Przesunięcie', 'offset', "f(@offset,0)+' °C'")
numtile(273, 115, 'Min. zasilania', 'minsup', "f(@minsup,0)+' °C'")
numtile(395, 109, 'Max. zasilania', 'maxsup', "f(@maxsup,0)+' °C'")

# wlasna krzywa P1-P7
body = """
const T=['-30°C','-20°C','-10°C','0°C','10°C','20°C','30°C'];
const pk=[@p1,@p2,@p3,@p4,@p5,@p6,@p7];
let h='<div class="g" style="background:rgba(30,35,43,.85);border-radius:'+u(8)+'"></div>'
 + P(28,819,'Własna krzywa – punkty (P1 – P7)',F(14.5,400,'#eef2f6'))
 + '<div style="position:absolute;left:'+u(12)+';right:'+u(12)+';top:'+u(28)+';bottom:'+u(6)+';border-radius:'+u(6)+';background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.06)"></div>';
for(let j=0;j<7;j++){const i=6-j;const cx=30+33+j*66;
 h+=C(cx,850,'P'+(i+1),F(15,600,'#fff'))+C(cx,872,T[i],F(14,400,'#e3e8ee'))
  +'<div style="position:absolute;left:'+u(cx-OX-27)+';top:'+u(885-OY)+';width:'+u(54)+';height:'+u(22)+';border-radius:'+u(6)+';background:rgba(70,78,90,.7);border:1px solid rgba(255,255,255,.08)"></div>'
  +C(cx,896,f(pk[i],0)+' °C',F(14.5,500,'#fff'));
 if(j>0) h+='<div style="position:absolute;left:'+u(cx-OX-33)+';top:'+u(838-OY)+';height:'+u(74)+';border-left:1px solid rgba(255,255,255,.07)"></div>';}
return h;
"""
el(18, 805, 485, 113, body)
for j in range(7):
    i = 6 - j
    el(30 + j * 66, 838, 66, 76, "return '';", template='hp_hit', tap=more('p%d' % (i + 1)),
       jstap={'a': 'num', 'k': 'p%d' % (i + 1), 'l': 'Własna krzywa P%d (%s °C)' % (i + 1, ['-30', '-20', '-10', '0', '10', '20', '30'][i]),
              'r': [30 + j * 66, 838, 66, 76], 's': 'P%d' % (i + 1)})

# ====================== TRENDY (apexcharts) ======================
el(520, 563, 495, 174, """
return %s + P(537,579,'Temperatury – trendy (24 h)',F(17.5,600,'#fff'))
 + '<div style="position:absolute;left:'+u(12)+';right:'+u(12)+';top:'+u(31)+';border-top:1px solid rgba(255,255,255,.1)"></div>';
""" % glass())

APEX = {
    'type': 'custom:apexcharts-card',
    'graph_span': '24h',
    'update_interval': '5min',
    'header': {'show': False},
    'yaxis': [{'min': 10, 'max': 60, 'decimals': 0,
               'apex_config': {'tickAmount': 5, 'labels': {'formatter': "EVAL:function(v){return Math.round(v)+' °C'}"}}}],
    'apex_config': {
        'chart': {'height': '100%', 'foreColor': '#c8d0da', 'fontFamily': FONT, 'background': 'transparent',
                  'toolbar': {'show': False}, 'zoom': {'enabled': False}},
        'grid': {'borderColor': 'rgba(255,255,255,0.08)', 'padding': {'top': -8, 'right': 4, 'bottom': -4, 'left': 0}},
        'legend': {'show': True, 'position': 'right', 'fontSize': '12px', 'labels': {'colors': '#dfe5ec'},
                   'markers': {'width': 16, 'height': 3, 'radius': 2}, 'itemMargin': {'vertical': 2}},
        'xaxis': {'labels': {'datetimeUTC': False, 'format': 'HH:mm', 'style': {'fontSize': '11px'}},
                  'axisBorder': {'show': False}, 'axisTicks': {'show': False}},
        'tooltip': {'theme': 'dark', 'x': {'format': 'HH:mm'}},
        'stroke': {'width': 2.2, 'curve': 'smooth'},
        'markers': {'size': 0},
    },
    'series': [
        {'entity': E['bt7'], 'name': 'CWU góra (BT7)', 'color': '#ff4d3a', 'group_by': {'func': 'avg', 'duration': '10min'}},
        {'entity': E['bt12'], 'name': 'Zasilanie (BT12)', 'color': '#ffab1a', 'group_by': {'func': 'avg', 'duration': '10min'}},
        {'entity': E['bt3'], 'name': 'Powrót (BT3)', 'color': '#29b6f6', 'group_by': {'func': 'avg', 'duration': '10min'}},
        {'entity': E['bt25'], 'name': 'Bufor CO (BT25)', 'color': '#9c6cff', 'group_by': {'func': 'avg', 'duration': '10min'}},
    ],
    'card_mod': {'style': "ha-card { background: none !important; box-shadow: none !important; border: none !important; height: 100%; }\n#graph-wrapper, #graph { height: 100%; }\n"},
    'style': pos(526, 597, 484, 138),
}
ELEMENTS.append(APEX)

# ====================== ZUZYCIE ENERGII ======================
el(1024, 563, 343, 174, """
const co=n(@e_co)||0, cw=n(@e_cwu)||0, s=co+cw;
const pc=s>0?co/s:0;
const r=57, c=2*Math.PI*r;
const pct=v=>s>0?Math.round(v/s*100):0;
const svg='<svg viewBox="0 0 343 174" style="position:absolute;inset:0;width:100%;height:100%;font-family:inherit">'
 + '<circle cx="86" cy="93" r="'+r+'" fill="none" stroke="'+(s>0?'#ffa31a':'#3a414c')+'" stroke-width="14"/>'
 + (s>0?'<circle cx="86" cy="93" r="'+r+'" fill="none" stroke="#1fa5f5" stroke-width="14" stroke-dasharray="'+(c*pc)+' '+c+'" transform="rotate(-90 86 93)"/>':'')
 + '<circle cx="86" cy="93" r="49" fill="rgba(14,17,22,.9)"/>'
 + '<text x="86" y="96" text-anchor="middle" font-size="19" font-weight="700" fill="#fff">'+f(@e_day,1)+' kWh</text>'
 + '<text x="86" y="118" text-anchor="middle" font-size="15" fill="#e3e8ee">dziś</text>'
 + '<rect x="166" y="52" width="13" height="13" rx="2" fill="#1fa5f5"/><text x="193" y="64" font-size="14.5" fill="#eef2f6">CO: '+co.toFixed(1)+' kWh ('+pct(co)+'%)</text>'
 + '<rect x="166" y="86" width="13" height="13" rx="2" fill="#ffa31a"/><text x="193" y="98" font-size="14.5" fill="#eef2f6">CWU: '+cw.toFixed(1)+' kWh ('+pct(cw)+'%)</text>'
 + '<line x1="166" y1="112" x2="330" y2="112" stroke="rgba(255,255,255,.12)"/>'
 + '<text x="168" y="137" font-size="14.5" fill="#e3e8ee">Miesiąc: <tspan font-weight="600" fill="#fff" dx="6">'+f(@e_month,1)+' kWh</tspan></text>'
 + '</svg>';
return GLASS + P(1042,579,'Zużycie energii',F(17.5,600,'#fff'))
 + '<div style="position:absolute;left:'+u(12)+';right:'+u(12)+';top:'+u(31)+';border-top:1px solid rgba(255,255,255,.1)"></div>' + svg;
""".replace('GLASS', glass()), template='hp_hit', tap=more('e_month'))

# ====================== KAFLE CZASOW ======================
def tile(x, w, icon, icol, label, vjs, ent):
    el(x, 745, w, 47, """
return %s + P(%d,768,I('%s',28,'%s')) + P(%d,757,'%s',F(13.5,400,'#dfe5ec')) + P(%d,776,%s,F(18,600,'#fff'));
""" % (glass(), x + 16, icon, icol, x + 62, label, x + 62, vjs), template='hp_hit', tap=more(ent))

tile(522, 173, 'mdi:clock-outline', '#ffffff', 'Czas pracy (dziś)', "dur(n(@t_all))", 't_all')
tile(702, 158, 'mdi:alarm', '#ffffff', 'Starty sprężarki', "f(@starts,0)", 'starts')
tile(868, 173, 'mdi:water-outline', '#29b6f6', 'Czas pracy CO', "dur(n(@t_co))", 't_co')
tile(1049, 163, 'mdi:water-boiler', '#29b6f6', 'Czas pracy CWU', "dur(n(@t_cwu))", 't_cwu')
tile(1220, 147, 'mdi:snowflake-melt', '#81d4fa', 'Odszranianie', "st(@defrost)||'–'", 'defrost')

# ====================== HARMONOGRAM (podsumowanie) ======================
# Od v1.11 harmonogramem rzadzi Home Assistant (blok "Harmonogram" pod mapa). Tu tylko podsumowanie.
ROWS_PL = [('Obniżenie CO', 'pl_noc'), ('Tryb CWU', 'pl_cwu'), ('Cyrkulacja CWU', 'pl_cyrk'), ('Grzałka', 'pl_grz'), ('Podgrzanie CWU', 'pl_boost')]
body = "const row=(y,n,en,sc)=>{const on=st(en)==='on', w=st(sc)==='on'; const c=!on?'#7d8894':(w?'#ffb300':'#43d343'); const t=!on?'wył.':(w?'w oknie':'poza oknem');\n"
body += " return P(540,y,'<span style=\"display:block;width:'+u(9)+';height:'+u(9)+';border-radius:50%;background:'+c+'\"></span>') + P(558,y,n,F(14,400,'#eef2f6')) + R(840,y,t,F(14,500,c));};\n"
body += "return %s + P(537,816,'Harmonogram',F(17.5,600,'#fff')) + R(840,817,'szczegóły niżej ↓',F(12,400,'#9fb0c0'))\n" % glass()
body += " + '<div style=\"position:absolute;left:'+u(10)+';right:'+u(8)+';top:'+u(29)+';border-top:1px solid rgba(255,255,255,.1)\"></div>'"
for i, (n, k) in enumerate(ROWS_PL):
    body += "\n + row(%d,'%s',@%s_en,@%s)" % (848 + i * 15, n, k, k)
body += ";"
el(522, 802, 328, 118, body, template='hp_hit', jstap={'a': 'schscroll'})

TOG = """
const on=entity&&entity.state==='on';
return '<div style="position:absolute;inset:0;border-radius:999px;background:'+(on?'linear-gradient(180deg,#36a3ff,#1a7fe0)':'#4a525e')+';box-shadow:'+(on?'0 0 '+u(8)+' rgba(33,150,243,.6)':'none')+'"></div>'
 + '<div style="position:absolute;top:'+u(2.5)+';'+(on?'right':'left')+':'+u(2.5)+';width:'+u(15)+';height:'+u(15)+';border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.4)"></div>';
"""
def toggle(x, y, ent, tap=None):
    el(x, y, 38, 20, TOG, entity=ent, template='hp_hit', tap=tap or {'action': 'toggle'})

# ====================== CYRKULACJA CWU ======================
el(861, 802, 235, 118, """
const inner='<div style="position:absolute;left:'+u(10)+';right:'+u(8)+';top:'+u(28)+';bottom:'+u(6)+';border-radius:'+u(6)+';background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.06)"></div>'
 + '<div style="position:absolute;left:'+u(10)+';right:'+u(8)+';top:'+u(71)+';border-top:1px solid rgba(255,255,255,.08)"></div>';
return %s + P(876,816,'Cyrkulacja CWU',F(17.5,600,'#fff')) + inner
 + P(884,852,I('mdi:autorenew',28,'#57e04a')) + P(928,843,'Czas pracy',F(13.5,400,'#dfe5ec')) + P(928,862,f(@hwc_run,0)+' min',F(16.5,600,'#fff'))
 + P(884,895,I('mdi:timer-outline',28,'#ffb300')) + P(928,886,'Czas postoju',F(13.5,400,'#dfe5ec')) + P(928,905,f(@hwc_still,0)+' min',F(16.5,600,'#fff'));
""" % glass())
# brak rejestru "cyrkulacja wl/wyl" -> wskaznik: wl. gdy czas pracy > 0, klik = ustawienia czasu pracy
el(1038, 843, 38, 20, TOG.replace("entity&&entity.state==='on'", "!((n(@hwc_run)||0)<=1&&(n(@hwc_still)||0)>=60)"), template='hp_hit', tap=more('hwc_run'), jstap={'a': 'hwc'})

# edytowalne wartosci w panelach (klik w wiersz = edytor ▲ ▼ / wpisanie / zapisz)
def numhit(x, y, w, h, ent, label, r, short=None):
    el(x, y, w, h, "return '';", template='hp_hit', tap=more(ent), jstap={'a': 'num', 'k': ent, 'l': label, 'r': r, 's': short or label})
numhit(878, 834, 152, 36, 'hwc_run', 'Cyrkulacja CWU – czas pracy', [870, 830, 130, 60], 'Czas pracy (min)')
numhit(878, 877, 152, 36, 'hwc_still', 'Cyrkulacja CWU – czas postoju', [870, 872, 130, 60], 'Czas postoju (min)')
# ====================== ANTYLEGIONELLA ======================
el(1106, 802, 261, 118, """
const L=st(@leg_last); let d='–';
if(L&&L!=='unknown'&&L!=='unavailable'){const dt=new Date(L); if(!isNaN(dt)) d=dt.toLocaleDateString('pl-PL',{day:'numeric',month:'short',year:'numeric'});}
const inner='<div style="position:absolute;left:'+u(10)+';right:'+u(8)+';top:'+u(28)+';bottom:'+u(6)+';border-radius:'+u(6)+';background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.06)"></div>';
const ln=y=>'<div style="position:absolute;left:'+u(48)+';right:'+u(14)+';top:'+u(y-OY)+';border-top:1px solid rgba(255,255,255,.08)"></div>';
return %s + P(1119,817,I('mdi:shield-check-outline',22,'#7ee04a')) + P(1146,817,'Antylegionella',F(17.5,600,'#fff')) + inner
 + P(1122,857,I('mdi:thermometer-high',30,'#eef2f6'))
 + P(1165,845,'Temperatura',F(14,400,'#eef2f6')) + R(1355,845,f(@leg_temp,1)+' °C',F(14.5,500,'#fff')) + ln(858)
 + P(1165,870,'Interwał',F(14,400,'#eef2f6')) + R(1355,870,f(@leg_int,0)+' dni',F(14.5,500,'#fff')) + ln(883)
 + P(1124,896,I('mdi:clock-outline',24,'#eef2f6')) + P(1165,896,'Ostatnie',F(14,400,'#eef2f6')) + R(1355,896,d,F(14.5,500,'#fff'));
""" % glass())
toggle(1314, 808, 'leg')
numhit(1118, 836, 240, 24, 'leg_temp', 'Antylegionella – temperatura końcowa', [1180, 830, 150, 60], 'Temperatura (°C)')
numhit(1118, 861, 240, 24, 'leg_int', 'Antylegionella – co ile dni', [1180, 858, 150, 60], 'Co ile dni')

# ====================== PARAMETRY PRACY ======================
PAR = [('mdi:thermometer', '#ff5a4a', 'BT1 – zewnętrzna', "f(@bt1)+' °C'"),
       ('mdi:thermometer', '#64b5f6', 'BT12 – zasilanie', "f(@bt12)+' °C'"),
       ('mdi:thermometer', '#4fc3f7', 'BT3 – powrót', "f(@bt3)+' °C'"),
       ('mdi:thermometer', '#ffb300', 'BT7 – CWU góra', "f(@bt7)+' °C'"),
       ('mdi:thermometer', '#81d4fa', 'BT6 – CWU środek', "f(@bt6)+' °C'"),
       ('mdi:storage-tank-outline', '#eef2f6', 'Bufor CO (BT25)', "f(@bt25)+' °C'"),
       None,
       ('mdi:flash', '#ffc21a', 'Moc szacowana', "f(@pwr,2)+' kW'"),
       ('mdi:fan', '#eef2f6', 'Sprężarka', "st(@cpr)==='on'?'Wł.':'Wył.'"),
       ('mdi:fan', '#eef2f6', 'Wentylator (stopień)', "f(@fan,0)"),
       ('mdi:pulse', '#eef2f6', 'Częstotliwość sprężarki', "f(@freq,0)+' Hz'"),
       ('mdi:waves-arrow-right', '#29b6f6', 'Przepływ (BF1)', "f(@flow,1)+' l/min'")]
body = "return %s + P(1392,579,'Parametry pracy <span style=\"'+F(14.5,400,'#e3e8ee')+'\">(aktualne)</span>',F(17,600,'#fff'))" % glass()
body += "\n + '<div style=\"position:absolute;left:'+u(12)+';right:'+u(12)+';top:'+u(31)+';border-top:1px solid rgba(255,255,255,.1)\"></div>'"
y = 611
ys = []
for row in PAR:
    if row is None:
        body += "\n + '<div style=\"position:absolute;left:'+u(12)+';right:'+u(12)+';top:'+u(%d)+';border-top:1px solid rgba(255,255,255,.16)\"></div>'" % (y - 7 - 563)
        y += 7
        continue
    ic, col, lab, vjs = row
    body += "\n + P(1392,%d,I('%s',21,'%s')) + P(1427,%d,'%s',F(14.5,400,'#eef2f6')) + R(1647,%d,%s,F(15,500,'#fff'))" % (y, ic, col, y, lab, y, vjs)
    body += "\n + '<div style=\"position:absolute;left:'+u(12)+';right:'+u(12)+';top:'+u(%d)+';border-top:1px solid rgba(255,255,255,.06)\"></div>'" % (y + 13 - 563)
    y += 27.5 if y < 760 else 28.5
el(1378, 563, 288, 358, body + ";")

# ====================== PRZEPLYW (animowane paski na rurach) ======================
# Sciezki w ukladzie tla 1672x941. Kierunek = kolejnosc punktow. Warstwa idzie pod wszystkie inne elementy.
def path(pts, r=12):
    """Polilinia z zaokraglonymi rogami (luk kwadratowy) -> atrybut d."""
    d = 'M%d,%d' % pts[0]
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        def towards(ax, ay, bx, by, k):
            L = math.hypot(bx - ax, by - ay) or 1
            k = min(k, L / 2)
            return ax + (bx - ax) * k / L, ay + (by - ay) * k / L
        ax, ay = towards(x1, y1, x0, y0, r)
        bx, by = towards(x1, y1, x2, y2, r)
        d += ' L%.1f,%.1f Q%d,%d %.1f,%.1f' % (ax, ay, x1, y1, bx, by)
    d += ' L%d,%d' % pts[-1]
    return d

FX, FY, FW, FH = 460, 100, 980, 420
PIPES = [  # (nazwa, punkty, goraca?, klucz encji po kliknieciu)
    ('sup',   [(566, 362), (718, 362)], True, 'bt12'),                                         # pompa -> zawor
    ('co',    [(738, 362), (822, 362), (835, 375), (835, 400), (847, 412), (890, 412)], True, 'bt12'),   # zawor -> bufor
    ('cwu',   [(738, 362), (782, 362), (793, 351), (793, 208), (805, 196), (945, 196)], True, 'bt7'),    # zawor -> CWU
    ('cwur',  [(945, 282), (829, 282), (817, 294), (817, 479), (829, 491), (892, 491)], False, 'bt3'),   # CWU -> GP12
    ('ret',   [(652, 374), (652, 480), (640, 493), (495, 493), (482, 481), (482, 462)], False, 'bt3'),   # powrot -> pompa
    ('dsup',  [(1052, 425), (1430, 425)], True, 'bt25'),                                        # bufor -> rozdzielacz
    ('dret',  [(1430, 494), (1052, 494)], False, 'bt71'),                                       # rozdzielacz -> bufor
    ('hwc',   [(1114, 122), (1141, 122), (1153, 134), (1153, 223), (1165, 235), (1240, 235), (1252, 247),
               (1252, 263), (1240, 275), (1116, 275)], True, 'hwc_run'),                           # cyrkulacja CWU
]
pj = json.dumps({k: path(pts) for k, pts, _, _ in PIPES})
meta = json.dumps({k: [hot, ent] for k, _, hot, ent in PIPES})
# klucze encji klikniecia jako @klucz (podstawi js())
kmap = '{' + ','.join("%s:@%s" % (k, ent) for k, _, _, ent in PIPES) + '}'
el(FX, FY, FW, FH, """
const D=%s, M=%s, K=%s;
const p=st(@prio), fl=n(@flow)||0, gp=n(@gp12)||0, cp=st(@cpr)==='on';
const run=fl>0.2||gp>0||cp||p==='Ogrzewanie'||p==='CWU';
const mode=!run?null:(p==='CWU'?'cwu':'co');
const hwc=%s;
const dist=%s;
const on={sup:!!mode,ret:!!mode,co:mode==='co',cwu:mode==='cwu',cwur:mode==='cwu',dsup:dist,dret:dist,hwc:hwc};
const sp=fl>0.2?Math.max(0.5,Math.min(2.6,3.2-fl*0.3)):1.6;
const T=Date.now()/1000;
let s='';
for(const k in D){ if(!on[k]) continue;
 const hot=M[k][0], c=hot?'#ff5a3c':'#36b4ff', g=hot?'rgba(255,90,60,.9)':'rgba(54,180,255,.9)';
 const d=(k==='hwc'||k==='dsup'||k==='dret')?1.9:sp;
 s+='<path d="'+D[k]+'" fill="none" stroke="'+c+'" stroke-opacity=".35" stroke-width="9" stroke-linecap="round" style="filter:blur(2px)"/>'
  +'<path class="fl" d="'+D[k]+'" stroke="'+(hot?'#ffd2c4':'#d4f0ff')+'" stroke-width="4.2" style="--d:'+d.toFixed(2)+'s;animation-delay:-'+(T%%d).toFixed(2)+'s;filter:drop-shadow(0 0 3px '+g+')"/>';}
for(const k in D) s+='<path d="'+D[k]+'" fill="none" stroke="transparent" stroke-width="16" pointer-events="stroke" style="cursor:pointer" data-k="'+K[k]+'"/>';
return '<svg viewBox="%d %d %d %d" style="position:absolute;inset:0;width:100%%;height:100%%;overflow:visible;pointer-events:none">'+s+'</svg>';
""" % (pj, meta, kmap, HWC, DIST, FX, FY, FW, FH), at=0)

# ====================== WENTYLATOR jednostki zewnetrznej ======================
# Srodek kratki na tle: ok. (163,404), promien ok. 72. Kreci sie, gdy sprezarka pracuje / jest czestotliwosc / stopien wentylatora.
BL = ''.join('<path transform="rotate(%.2f) scale(.9)" d="M0,-19 C14,-31 27,-52 19,-71 L3,-71 C9,-52 0,-34 -7,-19 Z" fill="url(#fb)" stroke="rgba(255,255,255,.16)" stroke-width=".6"/>' % (i * 360 / 7) for i in range(7))
el(88, 329, 150, 150, """
const on=st(@cpr)==='on'||(n(@freq)||0)>0||(n(@fan)||0)>0;
if(!on) return '';
const hz=n(@freq)||0, fs=n(@fan)||0;
const d=Math.max(0.28,Math.min(1.8,hz>0?1.9-hz/45:(fs>0?1.6-fs*0.25:1.2)));
return '<svg viewBox="-75 -75 150 150" style="position:absolute;inset:0;width:100%%;height:100%%;overflow:visible;pointer-events:none">'
 + '<defs><linearGradient id="fb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4a5159"/><stop offset="1" stop-color="#1b1f24"/></linearGradient>'
 + '<radialGradient id="fg" r="1"><stop offset=".25" stop-color="rgba(255,255,255,0)"/><stop offset="1" stop-color="rgba(255,255,255,.10)"/></radialGradient></defs>'
 + '<circle r="72" fill="rgba(14,16,19,.55)"/>'
 + '<g class="fan" style="--d:'+d.toFixed(2)+'s">%s</g>'
 + '<circle r="72" fill="url(#fg)"/></svg>';
""" % BL, template='hp_hit', tap=more('freq'), at=1)

# ====================== ZLOZENIE ======================
EXTRA = """:host { --u: calc(100cqw / 1672); }
.fan { animation: hpfan var(--d, .6s) linear infinite; }
@keyframes hpfan { to { transform: rotate(360deg); } }
.fl { fill: none; stroke-linecap: round; stroke-dasharray: 7 13; animation: hpfl var(--d, 1.6s) linear infinite; }
@keyframes hpfl { to { stroke-dashoffset: -20; } }
.g { position: absolute; inset: 0; box-sizing: border-box;
  background: linear-gradient(180deg, rgba(42,48,58,.80), rgba(20,24,31,.86));
  border: 1px solid rgba(255,255,255,.13); border-radius: calc(var(--u) * 9);
  box-shadow: 0 calc(var(--u) * 6) calc(var(--u) * 18) rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.07);
  -webkit-backdrop-filter: blur(5px); backdrop-filter: blur(5px); }
"""
CARD_STYLE = ['padding: 0', 'margin: 0', 'background: none', 'border: none', 'box-shadow: none',
              'border-radius: 0', 'height: 100%', 'width: 100%', 'overflow: visible', 'color: #eef2f6',
              'font-family: ' + FONT, 'line-height: 1.15', '--ha-card-background: none', 'cursor: default']
TEMPLATES = {
    'hp': {
        'show_name': False, 'show_icon': False, 'show_state': False, 'show_label': False,
        'tap_action': {'action': 'none'}, 'hold_action': {'action': 'none'}, 'double_tap_action': {'action': 'none'},
        'styles': {
            'card': [{k.split(': ', 1)[0]: k.split(': ', 1)[1]} for k in CARD_STYLE],
            'grid': [{'grid-template-areas': '"c"'}, {'grid-template-columns': '100%'}, {'grid-template-rows': '100%'},
                     {'height': '100%'}, {'width': '100%'}],
            'custom_fields': {'c': [{'position': 'relative'}, {'height': '100%'}, {'width': '100%'}, {'overflow': 'visible'}]},
        },
        'extra_styles': EXTRA,
    },
    'hp_hit': {'template': 'hp', 'styles': {'card': [{'cursor': 'pointer'}]}},
}

DASH = {
    'title': 'Pompa ciepła',
    'button_card_templates': TEMPLATES,
    'views': [{
        'title': 'Pompa ciepła', 'path': 'pompa-ciepla', 'type': 'panel', 'icon': 'mdi:heat-pump',
        'cards': [{
            'type': 'picture-elements',
            'image': '/local/hydrolution/tlo.png',
            'card_mod': {'style': "ha-card { container-type: inline-size; overflow: hidden; border-radius: 12px; }\n"},
            'elements': ELEMENTS,
        }],
    }],
}

class D(yaml.SafeDumper):
    pass
def str_rep(d, s):
    if '\n' in s:
        s = '\n'.join(l.rstrip() for l in s.split('\n'))
        return d.represent_scalar('tag:yaml.org,2002:str', s, style='|')
    return d.represent_scalar('tag:yaml.org,2002:str', s)
D.add_representer(str, str_rep)

HEAD = """# =====================================================================
# Dashboard HA "Pompa ciepla" - MHI Hydrolution (ESPHome hydrolution v5.3)
# Wymaga (HACS -> Frontend): button-card, apexcharts-card, card-mod
# Tlo: /config/www/hydrolution/tlo.png  (-> /local/hydrolution/tlo.png)
# Wklej CALOSC w: Ustawienia -> Dashboardy -> nowy dashboard -> Edytuj -> 3 kropki -> Edytor kodu (raw)
# Plik wygenerowany - pozycje w % tla 1672x941, czcionki skalowane do szerokosci karty (cqw).
# =====================================================================
"""
with open(OUT, 'w') as fh:
    fh.write(HEAD)
    yaml.dump(DASH, fh, Dumper=D, allow_unicode=True, sort_keys=False, width=4000)

# ====================== PODGLAD ======================
MOCK = {
    E['bt1']: '7.8', E['bt12']: '45.0', E['bt3']: '40.8', E['s1']: '34.0', E['bt25']: '33.6', E['bt71']: '29.8',
    E['bt7']: '49.8', E['bt6']: '48.1', E['freq']: '58', E['gp12']: '62', E['flow']: '6.2', E['fan']: '3',
    E['eladd']: '0', E['prio']: 'Ogrzewanie', E['defrost']: 'Nie', E['cpr']: 'on', E['hwmode']: 'Normalny',
    E['add']: 'off', E['leg']: 'on', E['curve']: '3', E['offset']: '0', E['minsup']: '25', E['maxsup']: '55',
    E['p1']: '55', E['p2']: '50', E['p3']: '45', E['p4']: '40', E['p5']: '36', E['p6']: '32', E['p7']: '28',
    E['hwc_run']: '5', E['hwc_still']: '15', E['leg_int']: '7', E['leg_temp']: '60', E['n_start']: '22',
    E['n_end']: '6', E['hw_hour']: '5', E['sch_n']: 'on', E['sch_hw']: 'on', E['stop_lux']: '58',
    E['stop_norm']: '50', E['stop_eco']: '47', E['pwr']: '3.42', E['cop']: '4.18', E['e_day']: '19.6',
    E['e_co']: '13.8', E['e_cwu']: '5.8', E['e_month']: '418.7', E['mode']: 'Auto', E['leg_days']: '6',
    E['leg_last']: '2026-11-14T12:00:00+01:00', E['t_all']: '3.333', E['t_co']: '2.683', E['t_cwu']: '0.65',
    E['starts']: '12',
}
items = []
for e in ELEMENTS:
    if e['type'] != 'custom:button-card':
        items.append({'apex': True, 'style': e['style']})
        continue
    body = e['custom_fields']['c'].strip()[3:-3]
    items.append({'style': e['style'], 'body': body, 'entity': e.get('entity')})
icons = sorted(set(re.findall(r"mdi:[a-z0-9-]+", json.dumps(items))))
with open('icons.json', 'w') as fh:
    json.dump(icons, fh)
import subprocess
imap = json.loads(subprocess.check_output(['node', '-e', "const m=require('@mdi/js');const n=JSON.parse(require('fs').readFileSync('icons.json'));const o={};for(const k of n){const c='mdi'+k.slice(4).split('-').map(w=>w[0].toUpperCase()+w.slice(1)).join('');o[k]=m[c]||'';if(!m[c])console.error('MISSING '+k)}console.log(JSON.stringify(o))"]))
html = open('preview_tpl.html').read().replace('__ICONS__', json.dumps(imap))
html = (html.replace('__ITEMS__', json.dumps(items)).replace('__MOCK__', json.dumps(MOCK))
        .replace('__EXTRAJ__', json.dumps(EXTRA)).replace('__FONT__', FONT))
open(PREVIEW, 'w').write(html)
print('elements', len(ELEMENTS))

# ====================== KARTA JS (HACS) ======================
if len(sys.argv) > 3:
    import base64
    JSOUT, VERSION = sys.argv[3], sys.argv[4]
    REV = {v: k for k, v in E.items()}
    TREND_BODY = r"""
const OX=526,OY=597;
const S=[['bt7','CWU góra (BT7)','#ff4d3a'],['bt12','Zasilanie (BT12)','#ffab1a'],['bt3','Powrót (BT3)','#29b6f6'],['bt25','Bufor CO (BT25)','#9c6cff']];
const X0=40,X1=346,Y0=10,Y1=114,lo=10,hi=60,now=Date.now(),t0=now-864e5;
const sx=t=>X0+(t-t0)/864e5*(X1-X0), sy=v=>Y1-(Math.max(lo,Math.min(hi,v))-lo)/(hi-lo)*(Y1-Y0);
let g='';
for(let v=lo;v<=hi;v+=10) g+='<line x1="'+X0+'" y1="'+sy(v)+'" x2="'+X1+'" y2="'+sy(v)+'" stroke="rgba(255,255,255,.08)"/><text x="'+(X0-5)+'" y="'+(sy(v)+4)+'" text-anchor="end">'+v+' °C</text>';
const d0=new Date(t0); d0.setMinutes(0,0,0); let t=d0.getTime();
while(t<=now){const d=new Date(t); if(t>=t0&&d.getHours()%4===0){g+='<line x1="'+sx(t)+'" y1="'+Y0+'" x2="'+sx(t)+'" y2="'+Y1+'" stroke="rgba(255,255,255,.06)"/><text x="'+sx(t)+'" y="'+(Y1+15)+'" text-anchor="middle">'+String(d.getHours()).padStart(2,'0')+':00</text>';} t+=36e5;}
let ln='', lg='';
S.forEach((s,i)=>{const pts=(H[s[0]]||[]).filter(p=>p[0]>=t0);
 const cur=states[E[s[0]]]; const v=cur?parseFloat(cur.state):NaN;
 const all=pts.concat(isNaN(v)?[]:[[now,v]]);
 if(all.length>1) ln+='<polyline points="'+all.map(p=>sx(p[0]).toFixed(1)+','+sy(p[1]).toFixed(1)).join(' ')+'" fill="none" stroke="'+s[2]+'" stroke-width="2.2" stroke-linejoin="round" style="filter:drop-shadow(0 0 2px '+s[2]+'88)"/>';
 lg+='<line x1="356" y1="'+(30+i*20)+'" x2="370" y2="'+(30+i*20)+'" stroke="'+s[2]+'" stroke-width="3" stroke-linecap="round"/><text x="375" y="'+(34+i*20)+'" font-size="11.5" fill="#dfe5ec">'+s[1]+'</text>';});
return '<svg viewBox="0 0 484 138" style="position:absolute;inset:0;width:100%;height:100%;font-family:inherit"><g font-size="11" fill="#c8d0da">'+g+'</g>'+ln+lg+'</svg>';
"""
    out = []
    for e in ELEMENTS:
        style = {k: v for k, v in e['style'].items()}
        if e['type'] != 'custom:button-card':
            body, keys, ent, tap, hist = TREND_BODY, ['bt7', 'bt12', 'bt3', 'bt25'], None, None, True
        else:
            body = e['custom_fields']['c'].strip()[3:-3]
            keys = []
            def sub(m):
                k = REV[m.group(1)]
                if k not in keys: keys.append(k)
                return 'E.' + k
            body = re.sub(r"'((?:sensor|binary_sensor|number|switch|select)\.[a-z0-9_]+)'", sub, body)
            ent = REV.get(e.get('entity')) if e.get('entity') else None
            if ent and ent not in keys: keys.append(ent)
            for k in e.get('_xkeys', []):
                if k not in keys: keys.append(k)
            t = e.get('tap_action')
            tap = None
            hist = False
            if t:
                if t['action'] == 'more-info': tap = {'a': 'more', 'k': REV[t['entity']]}
                elif t['action'] == 'toggle': tap = {'a': 'toggle', 'k': ent}
                elif t.get('service') == 'script.turn_on': tap = {'a': 'script', 's': t['target']['entity_id'].split('.', 1)[1]}
                elif t.get('service') == 'number.set_value':
                    tap = {'a': 'num', 'k': REV[t['data']['entity_id']], 'd': -1 if ')-1' in t['data']['value'] else 1}
                else: raise SystemExit('tap? %r' % t)
            if id(e) in JSTAP:
                tap = JSTAP[id(e)]
        out.append('{style:%s,keys:%s,ent:%s,tap:%s,hist:%s,fn:(states,entity,E,H)=>{%s\n}}' % (
            json.dumps(style), json.dumps(keys), json.dumps(ent), json.dumps(tap), 'true' if hist else 'false', body))
    bg = base64.b64encode(open('tlo.jpg', 'rb').read()).decode()
    src = open('card_tpl.js').read()
    import pkgspec
    # v1.61: sensor.hp_pakiet_wersja w pakiecie musi miec wersje z naglowka (stal na 1.49 od v1.49)
    _pt = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'packages', 'hydrolution_karta.yaml'), encoding='utf-8').read()
    _pv = re.search(r'unique_id: hp_pakiet_wersja\n(?:\s*#.*\n|.*\n)*?\s*state: "([0-9.]+)"', _pt)
    if not _pv or _pv.group(1) != pkgspec.pkg_version(_pt) or not re.search(r"const PKG_VER = '" + re.escape(pkgspec.pkg_version(_pt)) + "'", src):
        raise SystemExit('wersja pakietu niespojna: naglowek %s, sensor %s, PKG_VER w card_tpl.js' % (pkgspec.pkg_version(_pt), _pv and _pv.group(1)))
    PKGSPEC = pkgspec.build(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    for a, b in [('__PKG__', json.dumps(PKGSPEC, ensure_ascii=False, separators=(',', ':'))), ('__PKGYAML__', json.dumps(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'packages', 'hydrolution_karta.yaml'), encoding='utf-8').read(), ensure_ascii=False)), ('__VERSION__', VERSION), ('__ENTITIES__', json.dumps(E, indent=1)), ('__TREND__', json.dumps(['bt7', 'bt12', 'bt3', 'bt25'])),
                 ('__EXTRA__', json.dumps(EXTRA)), ('__FONT__', json.dumps(FONT)), ('__ELEMENTS__', ',\n'.join(out)), ('__BG__', bg)]:
        src = src.replace(a, b)
    open(JSOUT, 'w').write(src)
    print('js', len(src))
