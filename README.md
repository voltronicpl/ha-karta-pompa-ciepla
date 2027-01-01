# Karta HA – pompa ciepła MHI Hydrolution

Dashboard Home Assistant dla pompy MHI Hydrolution (RC-HY40-W = NIBE SMO 40) czytanej przez ESP (ESPHome `hydrolution` v5.3, emulacja MODBUS40).
Jedna karta `picture-elements` na tle `tlo.png`. Na tło nakładane są kafle, panele i wartości na żywo w stylu wzoru.

![podgląd](docs/podglad.png)

Podgląd jest wygenerowany z przykładowymi wartościami. Wykres trendów to w HA `apexcharts-card`, a na podglądzie jest tylko atrapa.

## Co jest w repo

| Plik | Do czego |
|---|---|
| `dashboard/pompa_ciepla.yaml` | cały dashboard (szablony button-card + widok panel z kartą) |
| `packages/hydrolution_karta.yaml` | pakiet HA: moc grzewcza, moc elektryczna (szacunek), COP, energia dziś/miesiąc, czasy pracy dziś, starty dziś, tryb systemu, antylegionella, skrypty przycisków trybu |
| `www/hydrolution/tlo.png` | tło 1672×941 |
| `docs/wzor.png` | wzór, z którego robiona była karta |
| `dist/ha-karta-pompa-ciepla.js` + `hacs.json` | karta JS dla HACS (`type: custom:ha-karta-pompa-ciepla`) i panel boczny (`ha-pompa-ciepla-panel`) |
| `dashboard/pompa_ciepla_js.yaml` | osobny dashboard (zakładka w menu) z kartą JS |
| `tools/` | generator: `python3 gen.py karta.yaml preview.html dist.js v1.x`, podgląd `node shot.js` / `node jsshot.js` |

Kod ESP (v5.3) nie jest w tym repo.

## Instalacja przez HACS (karta JS, zalecane)

Karta `custom:ha-karta-pompa-ciepla` to jeden plik JS. Nie potrzebuje button-card, apexcharts-card ani card-mod, a tło ma wbudowane.

1. HACS → ⋮ → **Custom repositories** → `https://github.com/voltronicpl/ha-karta-pompa-ciepla`, typ **Dashboard** → Dodaj → Pobierz. Przeładuj przeglądarkę.
2. Wgraj pakiet `packages/hydrolution_karta.yaml` tak jak w kroku 3 instalacji ręcznej niżej. Bez niego nie będzie COP, energii, czasów pracy ani przycisków trybu.
3. Dodaj kartę. Najlepiej w widoku typu **Panel**, wtedy zajmuje całą szerokość:
   ```yaml
   type: custom:ha-karta-pompa-ciepla
   # opcjonalnie:
   # image: /local/hydrolution/tlo.png     # własne tło 1672x941 zamiast wbudowanego
   # entities:                             # gdy masz inne ID encji
   #   bt1: sensor.moja_temperatura_zewnetrzna
   ```
   Klucze encji (`bt1`, `bt12`, `prio`, `pwr`…) są wypisane na początku pliku `dist/ha-karta-pompa-ciepla.js` (`DEFAULT_E`).

Wykres trendów 24 h karta rysuje sama z historii HA i odświeża go co 5 minut.

## Osobna zakładka w lewym menu HA

**Automatycznie (od v1.5):** po instalacji z HACS i przeładowaniu przeglądarki, przy pierwszym wejściu do HA na koncie **admina**, karta sama zakłada dashboard „Pompa ciepła” (`/pompa-ciepla`, ikona `mdi:heat-pump`) i pokazuje go w lewym menu. Nie trzeba ruszać `configuration.yaml`.
- Robi to tylko raz w danej przeglądarce. Jeśli dashboard `pompa-ciepla` już istnieje, nic nie zmienia.
- Na koncie bez uprawnień admina nic nie robi.
- Jak usuniesz ten dashboard, sam nie wróci. Gdybyś chciał, żeby karta założyła go jeszcze raz, w konsoli przeglądarki (F12) wpisz `localStorage.removeItem('hkpc_auto_dashboard')` i odśwież stronę.
- Żeby wyłączyć to w ogóle, przed instalacją wpisz w konsoli `localStorage.setItem('hkpc_auto_dashboard','off')`.

Jeśli wolisz zrobić to ręcznie:

**Sposób A, dashboard (najprościej):**
1. **Ustawienia → Dashboardy → Dodaj dashboard → Nowy dashboard od zera.** Tytuł „Pompa ciepła”, ikona `mdi:heat-pump`, włącz **Pokaż w pasku bocznym**.
2. Otwórz go i wejdź w **Edytuj → ⋮ → Edytor kodu (raw)**. Wklej `dashboard/pompa_ciepla_js.yaml` (widok typu Panel z kartą na całą szerokość).

**Sposób B, panel bez edytora dashboardów (`panel_custom`):** dopisz do `configuration.yaml` i zrestartuj HA:
```yaml
panel_custom:
  - name: ha-pompa-ciepla-panel
    url_path: pompa-ciepla
    sidebar_title: Pompa ciepła
    sidebar_icon: mdi:heat-pump
    module_url: /hacsfiles/ha-karta-pompa-ciepla/ha-karta-pompa-ciepla.js
    # config:                     # opcjonalnie, to samo co w karcie
    #   entities:
    #     bt1: sensor.moja_temperatura_zewnetrzna
```
Panel ma pasek z tytułem i przyciskiem menu. Karta jest dopasowana do ekranu (szerokość i wysokość).

## Instalacja ręczna (YAML, button-card)

1. **HACS → Frontend**: zainstaluj `button-card`, `apexcharts-card`, `card-mod` i przeładuj przeglądarkę.
   - HACS: https://hacs.xyz/docs/use/
   - button-card: https://github.com/custom-cards/button-card
     [![HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=custom-cards&repository=button-card&category=plugin)
   - apexcharts-card: https://github.com/RomRider/apexcharts-card
     [![HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=RomRider&repository=apexcharts-card&category=plugin)
   - card-mod: https://github.com/thomasloven/lovelace-card-mod
     [![HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=thomasloven&repository=lovelace-card-mod&category=plugin)
2. Skopiuj `www/hydrolution/tlo.png` do `/config/www/hydrolution/tlo.png`.
3. Skopiuj `packages/hydrolution_karta.yaml` do `/config/packages/`. W `configuration.yaml` dodaj (jeśli nie masz):
   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```
   Potem sprawdź konfigurację i zrestartuj HA.
4. **Ustawienia → Dashboardy → Dodaj dashboard** (od zera). Otwórz go, wejdź w **Edytuj → ⋮ → Edytor kodu (raw)** i wklej całość `dashboard/pompa_ciepla.yaml`.
5. ESP musi mieć wgrane v5.3, bo karta używa encji z v5.3: przepływ BF1, tryb pracy, ogrzewanie dozwolone, temp. stop CWU, wentylator i prąd jednostki zewnętrznej.

## Jak to działa

- Pozycje elementów są w % tła, więc karta skaluje się razem z obrazkiem. Czcionki są w jednostkach `cqw` (kontener = karta), więc też się skalują. Widok jest typu `panel`, czyli karta na całą szerokość.
- Kliknięcie w wartość otwiera okno encji (more-info). Przyciski robią tak:
  - **Tryb systemu**: odpala skrypty `script.hp_tryb_*`.
  - **Strzałki ‹ ›** przy krzywej: `number.set_value` ±1, z pilnowaniem min/max.
  - **Przełączniki**: harmonogram nocny, harmonogram CWU i antylegionella przełączają encje ESP.
- Encje mają domyślne ID z ESPHome (`sensor.hydrolution_...`). Jeśli masz inne, zmień je w `tools/gen.py` (słownik `E`) i wygeneruj plik jeszcze raz, albo zamień je ręcznie w YAML-u.

## Ograniczenia (uczciwie)

- **Tryb systemu Auto/CO/CWU/Urlop**: SMO40 nie ma takiego jednego rejestru. Mapowanie jest takie: Auto = tryb pracy Auto. CO = Ręczny + ogrzewanie dozwolone. CWU = Ręczny + ogrzewanie zablokowane. Urlop = tryb urlopowy. **Sprawdź na sterowniku**, zanim zaczniesz na tym polegać.
- **Bufor CO** pokazuje BT25 (zasilanie zewnętrzne), bo SMO40 nie ma osobnego czujnika bufora. Zasilanie i powrót CO to BT25 i BT71, a nie BT14/BT15 jak na wzorze. BT14 to gorące gazy, a BT15 to linia cieczy.
- **Moc elektryczna / COP** to szacunek: prąd jednostki zewnętrznej (rejestr 44866) × 230 V + grzałka. Napięcie zmienisz w pakiecie.
- **Moc grzewcza** liczona jest z przepływu BF1 × ΔT (BT12−BT3). Gdy przepływ = 0 albo go nie ma, brana jest wartość 44706 z ESP (całe kW).
- **Wentylator** pokazuje stopień (rejestr 44979), a nie %. SMO40 nie podaje % dla EB101.
- **Cyrkulacja CWU** nie ma rejestru stanu pompy. „Włączona” i przełącznik pokazują tylko, że czas pracy > 0. Kliknięcie otwiera nastawę.
- **Antylegionella – ostatnie** zapisuje HA w chwili, gdy BT7 dojdzie do temp. końcowej −1 °C. Do pierwszego przegrzania pokazuje „–”.
- **Krzywa grzewcza**: punkty P1–P7 są rysowane dla −30, −20, −10, 0, 10, 20, 30 °C, czyli tak jak w menu własnej krzywej NIBE. Przesunięcie krzywej jest doliczone. Pomarańczowa kropka to aktualne BT1 i zadane S1.
- Ostatni kafel w rzędzie (pusty na wzorze) pokazuje odszranianie.

## Harmonogram tygodniowy (od v1.11)

Pod mapą karta ma blok **„Harmonogram”**: plan Pn–Nd z osią 0–24 h dla pięciu funkcji (obniżenie CO, tryb CWU wg godzin, cyrkulacja CWU, grzałka, jednorazowe podgrzanie CWU). Okna przeciągasz myszą po osi (krok 15 min), klikasz, żeby edytować godziny, ⧉ kopiuje dzień na wszystkie dni, a **Zapisz harmonogram** wysyła plan do HA. Całością rządzi Home Assistant, ESP niczego nie planuje.

Wymagania:
1. Pakiet `packages/hydrolution_karta.yaml` (pomocnicze przełączniki, wartości i automatyzacje) i `packages: !include_dir_named packages` w `configuration.yaml`, potem przeładowanie konfiguracji.
2. Harmonogramy `schedule.hp_plan_*`: konto administratora klika w bloku **Utwórz harmonogramy**. Edycja okien też wymaga administratora.
3. Każdą funkcję włączasz jej przełącznikiem w bloku (domyślnie wyłączone, nic nie rusza ustawień pompy).

Poza oknem cyrkulacja ma pracę 1 min / postój 60 min, bo sterownik SMO40 nie ma pełnego wyłączenia.

## Zakładka Nauka i dopasowanie do ekranu (od v1.14)

Pod kartą są dwie zakładki: **Harmonogram** i **Nauka**. Nauka jest tylko do podglądu i nic nie zmienia w pompie.

- **Krzywa grzewcza: obecna i proponowana.** Karta bierze z historii HA (statystyki godzinowe recordera) temperaturę zewnętrzną BT1 i temperaturę w domu, a z Open-Meteo (`api.open-meteo.com`, położenie domu z ustawień HA) wiatr, zachmurzenie i nasłonecznienie z tych samych godzin. Liczy, przy jakich temperaturach zewnętrznych w domu było za ciepło lub za zimno (godziny 8–22), i ile trzeba przesunąć punkty P1–P7, żeby było równo. Do tego dokłada poprawkę na prognozę słońca i wiatru na najbliższe 12 h. Pod wykresem jest lista, co przesunęło propozycję. Punkty ustawiasz sam w panelu „Własna krzywa”.
- **Cyrkulacja CWU: proponowany harmonogram Pn–Nd** z historii obecności telefonów (`person.*`). Zasady: dom pusty = wyłączona, jesteście i nie śpicie = włączona, sen = wyłączona. Sen wykrywa z nocnych okien obecności bez aktywności (światła, media, ładowanie/ekran telefonów). Przycisk **Wyślij na główną** wpisuje okna do harmonogramu „Cyrkulacja CWU” w zakładce Harmonogram jako niezapisane zmiany. Zapisujesz sam przyciskiem „Zapisz harmonogram” (albo „Cofnij zmiany”). Przełącznik „Aktywne” nie jest ruszany.
- **Kafle** pokazują, ile dni historii faktycznie użyto do krzywej i do cyrkulacji.
- **Źródła nauki:** własna lista encji (temperatura w domu, osoby/telefony, aktywność, czujniki pogody). Dodajesz i usuwasz w zakładce Nauka. Lista jest zapisywana w HA (dane użytkownika frontendu) i nie zmienia samych encji. „Auto” wraca do wykrywania automatycznego.

Opcjonalnie w konfiguracji karty:
```yaml
nauka:
  cel: 21.5          # docelowa temp. w domu (domyślnie mediana z historii)
  dni_krzywa: 60     # max dni historii do krzywej (max 92)
  dni_cyrkulacja: 28 # max dni historii do cyrkulacji
dopasuj_ekran: true  # false = stare zachowanie (karta na całą szerokość)
# ekran_gora: 64     # ile px zajmuje pasek HA nad kartą (domyślnie mierzone)
```

**Dopasowanie do ekranu:** na komputerze mapa razem z całym dolnym rzędem paneli (krzywa grzewcza, P1–P7, przyciski) mieści się w oknie bez przewijania. Karta skaluje się z szerokości i wysokości okna z zachowaniem proporcji. Harmonogram i Nauka są niżej, po przewinięciu. Telefon (do 700 px) działa jak w v1.13.

## v1.15: automatyczna cyrkulacja, pomiar pompy, prognoza vs rzeczywistość, „Chcę w domu”

- **Automatyzacja cyrkulacji** (suwak w Nauce, `input_boolean.hp_auto_cyrk`, domyślnie wyłączony). Włączona: cyrkulacja CWU idzie wg harmonogramu „Cyrkulacja CWU” i obecności telefonów (`zone.home`). Wszyscy wyszli na 10 min = wyłączona, ktoś wrócił = od razu wg harmonogramu, pora snu blokuje (okna z Nauki omijają sen). Gdy jest włączona, stara automatyzacja `hp_plan_cyrk` czeka. Wymaga pakietu z tej wersji.
- W Nauce przy cyrkulacji: stan teraz i powód (pusty dom / ktoś jest / sen / poza oknem), czerwona kreska „teraz”, żółta kreska = obecny harmonogram na głównej, okna można poprawić ręcznie (przeciągnij = dodaj, klik = zmień/usuń, ⧉ = kopiuj dzień) przed „Wyślij na główną”.
- **Temperatura zewnętrzna z pompy (BT1)** idzie do nauki. Pakiet dodaje `sensor.hp_temperatura_zewnetrzna_bt1` (statystyki długoterminowe, własna historia). Open-Meteo jest tylko symulacją tam, gdzie pomiaru brak, i prognozą. Wykres: pomiar pompy vs symulacja, 7 dni wstecz + 2 dni do przodu.
- **Prognoza vs rzeczywistość:** prognoza Open-Meteo wydana dobę wcześniej (archiwum `previous-runs-api.open-meteo.com`) na tle pomiaru BT1, średni błąd, przechył i największa pomyłka.
- **„Chcę w domu: __ °C”** przy wykresie krzywej: proponowana krzywa liczy się dla tej temperatury w domu. Temperatura w domu z czujnika salonu (osobna pozycja w „Źródłach nauki”, wykrywany po nazwie „salon”, można zmienić).

### Co wkleić w HA (v1.15+), krok po kroku

1. HACS → „Karta pompy ciepła” → ⋮ → Pobierz najnowszą wersję → odśwież przeglądarkę (Ctrl+F5).
2. Zrób kopię `/config/packages/hydrolution_karta.yaml` (np. File editor → zapisz jako `hydrolution_karta.yaml.bak`), potem wklej tam całą treść `packages/hydrolution_karta.yaml` z repo. Dochodzi: `input_boolean.hp_auto_cyrk` (wyłączony), automatyzacja „HP auto: cyrkulacja CWU wg harmonogramu i obecności”, `sensor.hp_temperatura_zewnetrzna_bt1`. W starej automatyzacji „HP plan: cyrkulacja CWU” dochodzi tylko warunek „czekaj, gdy auto włączone”.
3. Narzędzia deweloperskie → YAML → „Sprawdź konfigurację”, potem przeładuj: Przełączniki (input boolean), Encje szablonów, Automatyzacje. Restart nie jest potrzebny.
4. Karta → zakładka **Nauka** → na dole „Źródła nauki” → „Czujnik salonu”: wpisz albo wybierz swój czujnik salonu (np. `sensor.czujnik_temperatury_salon_temperature`) → **Ustaw**. Karta sama szuka encji z „salon” w nazwie, więc zwykle jest już ustawiony.
5. Suwak „Automatyzacja cyrkulacji” w Nauce włączasz sam, kiedy chcesz.

## v1.17: pora wstawania

W Nauce przy cyrkulacji jest „Pora wstawania”, osobno Pn–Pt i So–Nd: **Auto** (mediana końca wykrytego snu z historii telefonów i aktywności; bez historii 6:30 w tygodniu i 8:00 w weekend) albo **Ręcznie** (godzina). Cyrkulacja dostaje okno od „wstanie − X min” (domyślnie 20, do zmiany) do pół godziny po wstaniu. Na wykresie jest znacznik ⏰ z godziną. Ustawienia zapisują się w HA razem ze „Źródłami nauki”. Pakietu HA nie trzeba zmieniać.

## v1.18: weekend = wstanie z czujników

Pora wstawania Pn–Pt jest stała (z historii albo ręcznie). W weekend godzina to tylko sugestia: pakiet dodaje `binary_sensor.hp_aktywnosc_w_domu` (światła, ruch/obecność, ekran telefonu, media), `input_datetime.hp_wstalismy` i automatyzację „HP auto: weekend - wstalismy (cyrkulacja)”. Przy włączonej automatyzacji cyrkulacji pierwsza aktywność rano w So/Nd (5:00–11:00, ktoś w domu) zapisuje godzinę wstania i włącza cyrkulację na 60 min. Bez sygnału zostaje okno z sugestii w harmonogramie. Wymaga wklejenia nowego pakietu (kroki jak wyżej, przeładuj też „Pomocnicy daty/czasu”).
Uwaga: jeśli jakieś światło świeci całą noc, sensor aktywności już jest „on” i rano nie zmieni stanu; wtedy działa tylko okno z sugestii.

## v1.19: po wyjściu / po wstaniu / Przelicz ze zmianami

- „Po wyjściu wszystkich wyłącz po __ min” (domyślnie 5) w Nauce, zapisywane w `input_number.hp_cyrk_po_wyjsciu` i używane przez automatyzację cyrkulacji.
- „i __ min po wstaniu” (domyślnie 30): okno po wstaniu trwa od X min przed do Y min po wstaniu (w weekend tyle trwa cyrkulacja po wykryciu wstania, `input_number.hp_cyrk_po_wstaniu`). Jeśli zwykle jesteście wtedy w domu i nie śpicie, łączy się z oknem obecności i wychodzi dłużej.
- „Przelicz” pokazuje, co się zmieniło od poprzedniego liczenia: lista różnic (punkty krzywej, pora wstawania, okna cyrkulacji dzień po dniu), szara przerywana linia na wykresie krzywej i szare ramki starych okien. Nic się nie zapisuje do harmonogramu bez „Wyślij na główną”.
- Wymaga wklejenia nowego pakietu (dwa nowe `input_number`). Karta przy pierwszym uruchomieniu wpisze w nie 5 i 30.

## v1.20: po wstaniu cyrkulacja chodzi, dopóki jesteście w domu

Propozycja w Nauce to jedno okno na dzień: od „X min przed wstaniem” aż do pory snu (pora snu z historii, osobno dla każdego dnia tygodnia). W tym oknie automatyzacja trzyma cyrkulację włączoną cały czas, dopóki ktoś jest w domu. Wyłącza się, gdy wszyscy wyjdą (po czasie „po wyjściu”, domyślnie 5 min) albo gdy kończy się okno, czyli zaczyna się pora snu. Gdy ktoś wróci, od razu się włącza. W weekend rusza od wykrytego wstania i chodzi tak samo. Pole „min. __ min pracy po wstaniu” (domyślnie 30) to teraz minimalny czas pracy od startu okna rano albo od wykrycia wstania, nawet jeśli wszyscy wyjdą wcześniej. Automatyzacja sprawdza stan co 5 min. Wymaga wklejenia nowego pakietu.

## v1.21: weekend też z poboru ciepłej wody, bez „min. pracy po wstaniu”

- **Usunięte:** pole „min. __ min pracy po wstaniu” i `input_number.hp_cyrk_po_wstaniu` (opisy przy v1.19 i v1.20 wyżej są już nieaktualne w tym punkcie). Po wstaniu cyrkulacja chodzi do wyjścia ostatniego telefonu (+ „po wyjściu”, domyślnie 5 min) albo do pory snu.
- **Dodane:** drugi sygnał wstania w weekend (5:00–11:00): pobór ciepłej wody. Pakiet liczy tempo zmiany temperatury środka zasobnika CWU (`sensor.hp_cwu_srodek_zmiana`, pochodna BT6). Spadek szybszy niż 0,06 °C/min przez 30 s = ktoś odkręcił ciepłą wodę → zapis godziny wstania i start cyrkulacji (przy włączonej automatyzacji). Który sygnał zadziałał, zapisuje `input_text.hp_wstalismy_zrodlo` (woda / aktywnosc), a karta to pokazuje.
- Czujnik przepływu BF1 pompy mierzy przepływ w obiegu pompy, nie w kranie, więc nie nadaje się do wykrycia odkręcenia wody. Dlatego sygnałem jest spadek BT6.
- Wymaga wklejenia nowego pakietu (przeładuj też Pomocników tekstowych i liczbowych). Stary `input_number.hp_cyrk_po_wstaniu` po wklejeniu zniknie z HA sam.

## v1.22: karta sama wykrywa stary pakiet w HA

**Wersja pakietu HA: 1.22.** Pakiet `packages/hydrolution_karta.yaml` ma na górze „WERSJA PAKIETU” i dodaje `sensor.hp_pakiet_wersja` (stan = numer wersji). Karta porównuje go z wersją, której oczekuje, i sprawdza, czy są encje i automatyzacje z pakietu: `input_boolean.hp_auto_cyrk`, `input_number.hp_cyrk_po_wyjsciu`, `input_datetime.hp_wstalismy`, `input_text.hp_wstalismy_zrodlo`, `sensor.hp_cwu_srodek_zmiana`, `binary_sensor.hp_aktywnosc_w_domu`, `sensor.hp_temperatura_zewnetrzna_bt1`, automatyzacje `hp_auto_cyrk` i `hp_auto_wstali`.

Jeśli czegoś brakuje albo wersja jest starsza, na górze karty pojawia się żółty pasek „Masz stary pakiet w HA” (klik = przejście do Nauki), a w Nauce żółta ramka z listą brakujących rzeczy i instrukcją:

1. Zrób kopię `/config/packages/hydrolution_karta.yaml`.
2. Wklej tam całą treść `packages/hydrolution_karta.yaml` z repo.
3. Narzędzia deweloperskie → YAML → Sprawdź konfigurację.
4. **Pełny restart HA** (Ustawienia → ⋮ → Uruchom ponownie). Samo przeładowanie nie wystarcza, bo dochodzą nowe pomocniki i sensory szablonów.

## v1.23: harmonogram „Automatyczny” i CWU wg taryfy G12

**Wersja pakietu HA: 1.23.** Trzeba wkleić nowy pakiet i zrobić **pełny restart HA**.

- **Główna → Harmonogram:** gdy w Nauce jest włączona „Automatyzacja cyrkulacji” (albo nowa „Automatyzacja CWU”), zakładka „Cyrkulacja CWU” (albo „Tryb CWU”) ma znaczek **auto** i napis **Automatyczny**. Karta sama wpisuje do harmonogramu w HA plan z Nauki (sprawdza co kilka minut, zapisuje tylko, gdy plan się zmienił). Ręczna edycja tego harmonogramu jest wtedy zablokowana. Wyłączysz automatyzację w Nauce i znowu edytujesz sam.
- **Nauka → CWU: grzanie wody w taniej taryfie G12:** wykres Pn–Nd z tanimi strefami G12, zużyciem ciepłej wody (szybkie spadki BT6 z ostatnich 14 dni), pracą sprężarki na CWU (ostatni tydzień) i propozycją okien grzania. Propozycja = tanie strefy, po których do następnej taniej zużywacie wodę (próg 0,5 °C, do zmiany). Każdy dzień ma co najmniej jedną strefę. „Wyślij na główną” wpisuje to do harmonogramu „Tryb CWU” (bez auto trzeba kliknąć „Zapisz harmonogram”).
- **Taryfa:** PGE G12 standard, codziennie cały rok 22:00–6:00 i 13:00–15:00. Godziny zmieniasz w Nauce (`input_text.hp_g12_strefy`, format `22:00-06:00,13:00-15:00`), jest też opcja „So–Nd cała doba tania” (`input_boolean.hp_g12_weekend_tani`, domyślnie wyłączona).
- **Automatyzacja CWU** (`input_boolean.hp_auto_cwu`, domyślnie wyłączona, suwak w Nauce), automatyzacja „HP auto: CWU wg taryfy G12”:
  - w oknie harmonogramu „Tryb CWU” (tania strefa) ustawia tryb „w oknie” (domyślnie **Luksus**), czyli nagrzewa na zapas;
  - poza oknem ustawia tryb „poza oknem” (domyślnie **Normalny**), więc pompa dogrzeje drugi raz dopiero, gdy woda spadnie poniżej progu Normalnego;
  - gdy do okna zostało ≤ 30 min (`input_number.hp_cwu_czekaj_min`, do zmiany w Nauce), ustawia **Ekonomiczny** i czeka na tanią strefę;
  - pusty harmonogram = okna z samej taryfy (`binary_sensor.hp_g12_tania_strefa`). Gdy jest włączona, stara „HP plan: tryb CWU wg godzin” czeka.
- Nowe w pakiecie: `binary_sensor.hp_g12_tania_strefa`, `sensor.hp_g12_do_taniej`, `input_boolean.hp_auto_cwu`, `input_boolean.hp_g12_weekend_tani`, `input_number.hp_cwu_czekaj_min` (karta wpisze 30 przy pierwszym uruchomieniu), `input_text.hp_g12_strefy`, automatyzacja `hp_auto_cwu`. W „HP plan: tryb CWU wg godzin” doszedł warunek „czekaj, gdy auto CWU włączone”.

## v1.24: poprawka nazwy encji taryfy G12

W v1.23 encja tanie strefy powstawała w HA jako `binary_sensor.hp_g12_tania_strefa` (HA bierze ID z nazwy „HP G12 tania strefa”), a pakiet i karta szukały `binary_sensor.hp_g12_tania`. Przez to „do taniej” liczyło źle w taniej strefie i karta pokazywała stary pakiet. Teraz wszędzie jest `binary_sensor.hp_g12_tania_strefa`. **Wersja pakietu: 1.24.** Po wklejeniu wystarczy przeładować „Encje szablonów” i „Automatyzacje” (pełny restart też jest OK).

## v1.25: suwaki w Nauce przełączają się od razu, CWU przy małej historii

- **Poprawka:** po kliknięciu suwaka w Nauce (Automatyzacja cyrkulacji / CWU) przycisk zostawał z focusem i karta wstrzymywała odświeżanie, więc suwak wyglądał na martwy, a drugi klik wyłączał z powrotem. Teraz odświeżanie wstrzymuje się tylko przy pisaniu w polu.
- **Poprawka:** przy mniej niż 7 dniach historii zużycia wody (albo bez każdego dnia tygodnia) propozycja CWU = wszystkie tanie strefy (wcześniej przy pustej historii zostawała tylko 13–15, bez nocy). Liczenie dni historii obejmuje też bieżący dzień. Przy remisie wybierana jest dłuższa strefa (noc).
- Pakiet HA bez zmian (1.24).

## v1.26: tryby CWU na wykresie, Priorytet pracy = Auto / Ręcznie

- **Nauka → CWU:** wykres w kolorach trybu CWU: niebieski = tryb „w oknie” (domyślnie **Luksus**, grzanie w taniej strefie), fioletowy = **Ekonomiczny** (ostatnie 30 min przed tanią, czeka), szary = tryb „poza oknem” (domyślnie **Normalny**, dogrzewa tylko poniżej progu). Godziny przy blokach, legenda.
- **Główna → Harmonogram → Tryb CWU:** pod osią każdego dnia pasek z tymi samymi kolorami (Ekonomiczny tylko przy włączonej automatyzacji CWU, bo tylko ona go ustawia).
- **Priorytet pracy** (lista statusów w panelu po prawej): kliknięcie otwiera wybór **Auto** / **Ręcznie** (`select.hydrolution_tryb_pracy`, rejestr 47137). Auto = pompa sama decyduje CO/CWU. Po wybraniu Ręcznie są dwa przełączniki: **CO** (`switch.hydrolution_ogrzewanie_dozwolone`, 47371) i **CWU** (`switch.hydrolution_produkcja_cwu`, 47387). CO wł/wył działa tylko w trybie Ręczny / Tylko grzałka; „Produkcja CWU” na SMO40 może nie działać. Sam „Priorytet pracy” (43086) to tylko odczyt tego, co pompa robi teraz.
- Pakiet HA i ESP bez zmian (pakiet 1.24).

## v1.27: woda zawsze Normalny, w taniej strefie luksus jednorazowy z wstrzymanym CO (pakiet 1.25)

- **Tryb CWU zawsze Normalny** (tryb „poza oknem”). ≤ 30 min przed tanią strefą: **Ekonomiczny**, czeka.
- **Wejście w tanią strefę G12** (22–6, 13–15), gdy BT7 < cel luksusu − 2 °C: **luksus jednorazowy** (`select.hydrolution_podgrzanie_cwu_jednorazowe` = Jednorazowo, rejestr 48132), **tryb pracy Ręczny** i **ogrzewanie CO wyłączone**, cała moc idzie w wodę. Najwyżej raz na 90 min.
- **Koniec:** BT7 doszło do celu luksusu albo luksus się skończył → **tryb pracy Auto + ogrzewanie dozwolone**.
- **Bezpieczniki (CO nie zostaje wyłączone na stałe):** maks. czas luksusu (Nauka → CWU, domyślnie **60 min**, `input_number.hp_cwu_lux_max`), restart HA, wyjście z taniej strefy, wyłączenie automatyzacji CWU → wraca na Auto + CO.
- **Przycisk „CWU”** na głównej robi to samo (luksus jednorazowy + CO wstrzymane do zagrzania, max czas jak wyżej), już nie wyłącza CO na stałe. **„Auto”** przerywa i od razu wraca na Auto z CO.
- Nauka → CWU: pole „maks. czas luksusu”, linia stanu (tryb pracy, CO, podgrzanie jednorazowe, ile trwa luksus).
- Pakiet HA **1.25**: nowe `input_number.hp_cwu_lux_max`, `input_text.hp_cwu_boost`, `input_datetime.hp_cwu_boost_ostatnio`, skrypty `hp_cwu_boost_start` / `hp_cwu_boost_stop`, automatyzacja `hp_cwu_boost_koniec`; zmienione `hp_auto_cwu`, `hp_tryb_auto`, `hp_tryb_co`, `hp_tryb_cwu`. Wklej pakiet i zrób **pełny restart HA**.

## v1.28: karta sama instaluje i aktualizuje pakiet HA (bez wklejania plików)

- **Nauka → „Zainstaluj / napraw pakiet”** (tylko konto administratora HA). Karta najpierw pokazuje listę tego, co dołoży, a zakłada dopiero po kliknięciu. Robi to przez API Home Assistanta, bez restartu:
  - pomocniki `input_boolean` / `input_number` / `input_text` / `input_datetime` / `input_select` (wartości domyślne tylko dla świeżych: 5 min po wyjściu, 60 min luksus, 30 min czekaj, strefy G12, Luksus / Normalny, −2 / 0, 60 / 0),
  - skrypty i automatyzacje (do `scripts.yaml` i `automations.yaml`, z opisem „Utworzone przez kartę…”),
  - czujniki szablonowe, liczniki `utility_meter`, `history_stats` i `derivative` jako pomocnicy z interfejsu (te same nazwy encji co w pakiecie YAML),
  - czujnik „antylegionella ostatnio” (w YAML jest wyzwalany szablonem, czego API nie umie) karta robi jako pomocnik + automatyzacja + szablon, pod tą samą nazwą encji.
- **Aktualizacje same z HACS:** gdy pakiet jest zainstalowany przez kartę (`input_text.hp_pakiet_karta` = wersja), po aktualizacji karty dokłada brakujące i poprawia **swoje** elementy zmienione w nowszej wersji, i pokazuje komunikat, co zrobiła. Twoich własnych encji i automatyzacji nie rusza, niczego nie kasuje.
- **Pakiet YAML ma pierwszeństwo:** gdy w HA jest plik `packages/hydrolution_karta.yaml`, karta niczego nie zakłada (żeby nie było podwójnych encji i automatyzacji). Pokazuje, co jest nowe, i dwie drogi: A) wkleić nowy plik + pełny restart (jak dotąd), B) raz zmienić nazwę pliku na `hydrolution_karta.yaml.bak`, pełny restart, potem „Zainstaluj / napraw pakiet”, i od tej pory aktualizuje się samo.
- Po pakiecie YAML HA zostawia w rejestrze encji stare wpisy czujników szablonowych (encja „niedostępna”), które trzymają nazwy. Karta je pokazuje i daje przycisk **„Zwolnij nazwy”** (usuwa tylko te osierocone wpisy, na kliknięcie; historia zostaje), albo usuwasz je sam w Ustawienia → Encje.
- Plik `packages/hydrolution_karta.yaml` zostaje w repo jako plan B (wersja pakietu bez zmian: 1.25). Spis dla karty generuje `tools/pkgspec.py` z tego pliku (wersja każdego elementu z historii gita).
- Sprawdzone na testowym Home Assistant 2026.2: instalacja od zera, przejście z pakietu YAML (zwolnienie nazw + instalacja, te same nazwy encji) i samoczynna aktualizacja ze starszej wersji (zmiana zachowuje ustawione wartości).

## v1.29: bez duplikatów przy kilku otwartych urządzeniach

- Instalacja / aktualizacja pakietu przez kartę ma teraz blokadę wspólną dla wszystkich przeglądarek i telefonów admina (w danych użytkownika HA). Wcześniej, gdy karta była otwarta naraz np. na komputerze i telefonie, oba urządzenia zakładały to samo i powstawały duplikaty czujników z „_2” albo „hydrolution_hp_…”.
- Przed założeniem czujnika karta jeszcze raz sprawdza, czy ktoś go w międzyczasie nie założył.

## v1.30: dane przy kropce krzywej, temperatura domu przy rozdzielaczu

- **Krzywa grzewcza:** przy żółtej kropce jest teraz opis: temperatura powietrza (BT1) → zadana temperatura wody (S1) oraz aktualne zasilanie CO (BT25). Po najechaniu na kropkę to samo w podpowiedzi.
- **Mapa:** obok rozdzielacza (ogrzewanie podłogowe) zielony znacznik **„W domu (salon)”** z temperaturą z czujnika salonu ustawionego w Nauce → „Źródła nauki” (albo wykrytego automatycznie). Kliknięcie otwiera encję. Można nadpisać w konfiguracji karty: `entities: {dom: sensor.twoj_czujnik}`.

## v1.31: wybór trybu CWU dla taniej i drogiej strefy (pakiet 1.31)

- **Nauka → CWU:** dwa nowe wybory: **„tryb w taniej strefie”** (domyślnie **Ekonomiczny**) i **„tryb w drogiej strefie”** (domyślnie **Normalny**), opcje Ekonomiczny / Normalny / Luksus / Smart. Automatyzacja CWU ustawia w taniej strefie wybrany tryb, w drogiej drugi, a gdy do taniej zostało ≤ „czekaj” minut, dalej Ekonomiczny (czeka).
- **Luksus jednorazowy z v1.27** (tryb pracy Ręczny + CO wstrzymane, aż woda dojdzie do celu luksusu) jest teraz osobną opcją **„luksus jednorazowy w taniej (CO wstrzymane)”**, **domyślnie WYŁĄCZONĄ**. Wyłączenie jej w trakcie luksusu z automatu od razu wraca na Auto z CO.
- Pakiet HA **1.31**: nowe `input_select.hp_cwu_tryb_tania` i `input_boolean.hp_cwu_lux_tania`; zmienione automatyzacje `hp_auto_cwu` i `hp_cwu_boost_koniec`. Tryb w drogiej strefie to istniejący `input_select.hp_cwu_tryb_poza` (ten sam, co w harmonogramie „Tryb CWU”). Pakiet z karty: karta sama dołoży i zaktualizuje te elementy (konto admina, zakładka Nauka). Pakiet w pliku YAML: wklej nowy `packages/hydrolution_karta.yaml` i zrób **pełny restart HA**.

## v1.32: Nauka → wykres doby 00–24 (plan i realnie)

- **Nauka → „Doba 00–24: plan i realnie”** (nowa sekcja pod krzywą grzewczą): cała doba na osi godzin, **linia ciągła = realnie** z historii HA, **przerywana = proponowany plan**. Przełączniki: **Woda CWU (BT7)**, **Zasilanie CO (BT25)**, **Dom (salon)** oraz **Dziś / Wczoraj**.
  - **CWU:** plan to symulacja wody: okna grzania CWU z Nauki (niebieski pasek), tryb w taniej / drogiej strefie, temp. stop trybów, średni pobór wody z historii tego dnia tygodnia.
  - **CO:** plan = zasilanie z proponowanej krzywej (i cienka linia z obecnej krzywej) dla temperatury na zewnątrz w danej godzinie (BT1, dalej prognoza Open-Meteo). Dodatkowo realna wartość zadana pompy S1.
  - **Dom:** plan = temperatura „Chcę w domu” (albo mediana z historii).
- Zaznaczone: **tania strefa G12** (zielone tło), **teraz** (czerwona kreska), **minimum** (czerwona kropka) i **największy spadek** (czerwona kropkowana). Kafle: najniżej, największy spadek, realnie vs plan, czas pracy sprężarki.
- Opcjonalne **słupki pracy sprężarki** (minuty w godzinie, niebieskie = CWU), można wyłączyć.
- Bez nowych encji i bez zmian pakietu (zostaje 1.31). Historia czytana przez API HA. Wykres nic nie zmienia w pompie.

## v1.33: ręczne włączenie cyrkulacji z karty ma pierwszeństwo (pakiet 1.33)

- Klik w pompkę cyrkulacji na głównej włącza ją na X min (domyślnie 60, ustawiasz w Nauka → Cyrkulacja: „Klik w pompkę na głównej włącza cyrkulację na … min”). W tym czasie praca 60 min / postój 0, a automatyzacje „cyrkulacja wg harmonogramu i obecności” i „plan cyrkulacji” jej nie nadpisują (wcześniej automatyzacja co 5 min wyłączała ją z powrotem). Drugi klik wyłącza od razu.
- Po czasie przejmuje automatyzacja albo plan. Gdy oba są wyłączone, cyrkulacja się wyłącza (praca 1 / postój 60).
- Pakiet HA **1.33**: nowe `input_datetime.hp_cyrk_wymus_do`, `input_number.hp_cyrk_wymus_min`, automatyzacja `hp_cyrk_wymus`; zmienione `hp_plan_cyrk` i `hp_auto_cyrk` (czekają, dopóki trwa wymuszenie). Nic nie usunięte. Pakiet z karty: karta sama dołoży elementy (konto admina, zakładka Nauka). Pakiet w pliku YAML: wklej nowy `packages/hydrolution_karta.yaml` i zrób **pełny restart HA**.
- Bez pakietu 1.33 klik działa jak wcześniej.

## v1.34: plan tygodnia w ESP, działa bez HA (pakiet 1.34, ESP v5.5)

- Nowa automatyzacja `hp_esp_plan` wysyła do ESP plan tygodnia (Pn–Nd, co 15 min) z harmonogramów: tryb CWU (okna; przy automatyzacji CWU bez harmonogramu strefy G12), cyrkulacja, obniżenie CO, grzałka, plus czasy i tryby. Wysyła tylko przy zmianie (co 15 min sprawdza), więc nie zużywa flasha ESP.
- ESP v5.5 (osobny plik, nie w repo) trzyma plan we flashu. Gdy HA nie odpowiada ponad 5 min, ESP co minutę porównuje pompę z planem i zapisuje tylko różnice; tydzień powtarza się w kółko. Zegar z internetu (SNTP) albo z HA. Bez HA nie ma obecności telefonów, wykrywania wstania i luksusu jednorazowego.
- ESP v5.5 pilnuje też „Produkcja CWU” (47387): wyłączona = włącza (przełącznik „Pilnuj produkcji CWU”).
- Karta: zakładka Harmonogram pokazuje „Plan w ESP zapisany …” i „Teraz steruje ESP (brak HA)”.
- Pakiet HA **1.34**: nowa automatyzacja `hp_esp_plan`; nic nie zmienione ani usunięte. Bez ESP v5.5 automatyzacja nic nie robi. Wymaga HA z akcją `schedule.get_schedule`.

## v1.36 (jedna wersja razem z v1.35): potwierdzenia zmian, plan cyrkulacji liczony w HA, pamięci krzywej, historia pracy, prąd (pakiet 1.36)

- Przyciski Auto / CO / CWU / Urlop i pompka cyrkulacji: po kliknięciu od razu **fioletowe** (czeka), **zielone**, gdy HA / pompa potwierdzi stan (`sensor.hp_tryb_systemu`, czasy cyrkulacji). Bez potwierdzenia w 90 s: czerwona obwódka.
- Nauka: nad zmienionym ustawieniem zielony napis „✓ Zmienione i zapisane” (dopiero gdy HA przyjął zapis), znika po 3 s. Błąd = czerwony „Nie zapisano”.
- Pompka cyrkulacji na rurach 2× większa.
- Plan cyrkulacji liczy HA sam, bez otwartej karty: `hp_cyrk_przelicz` (przy wyjściu / powrocie telefonów, zmianie modelu, raz na dobę 0:05, po starcie HA) z `input_text.hp_cyrk_model` + `hp_cyrk_obecnosc` (wysyła karta z Nauki) do `input_text.hp_cyrk_plan`. `hp_cyrk_nauka` poprawia porę snu i wstawania po każdej nocy (3/4 starej + 1/4 nowej; pory ręczne nie są ruszane). Przy włączonej automatyzacji cyrkulacji `hp_auto_cyrk` i `hp_esp_plan` biorą ten plan; harmonogram HA jest jego kopią (HA nie ma akcji do zapisu harmonogramu, wpisuje go karta po otwarciu).
- Harmonogram: przy każdej funkcji znacznik „✓ zapisany do ESP dd.mm gg:mm” albo „⏳ jeszcze nie w ESP”.
- Nauka → Pamięci krzywej: **Wzorcowa** i **Robocza** (`input_text.hp_krzywa_wzorcowa` / `hp_krzywa_robocza`), każdą zapisujesz osobno; **Fabryczna** stała w karcie (P1–P7: 40, 30, 29, 28, 25, 18, 5), tylko „Przywołaj fabryczną” do otwartej pamięci. „Wyślij … na główną” pokazuje porównanie pompa / wysyłane i zapisuje do pompy dopiero po „Potwierdź”.
- Postój cyrkulacji min. **1 min** (sterownik nie przyjmuje 0): `input_number.hp_cyrk_postoj` min 1, wymuszenie z karty = praca 60 / postój 1. ESP v5.6 (osobny plik, nie w repo) ma to samo.
- Kolory trybu CWU na pasku i w legendzie: Luksus różowy, Normalny fioletowy, Ekonomiczny zielony (pasek pokazuje faktyczny tryb z wyborów w taniej / drogiej strefie). Okna automatycznego harmonogramu jasnoróżowe.
- Pakiet HA (zmiany z części v1.35): nowe `input_text.hp_cyrk_model`, `hp_cyrk_obecnosc`, `hp_cyrk_plan`, `hp_krzywa_wzorcowa`, `hp_krzywa_robocza`, `input_datetime.hp_cyrk_plan_przeliczony`, `hp_nauka_sen`, `hp_nauka_wstanie`, automatyzacje `hp_cyrk_przelicz`, `hp_cyrk_nauka`; zmienione `hp_auto_cyrk`, `hp_plan_cyrk`, `hp_cyrk_wymus`, `hp_esp_plan`, `input_number.hp_cyrk_postoj`. Nic nie usunięte. Pakiet z karty: karta sama dołoży / zaktualizuje elementy. Pakiet w pliku YAML: wklej nowy plik i **pełny restart HA**.
- Harmonogram (CWU, cyrkulacja, grzałka, podgrzanie): rzędy po datach, domyślnie dziś w 4. rzędzie, 3 dni wstecz i 3 w przód. Zakres: ±3 dni, Dziś, Wczoraj, Ten / Poprzedni tydzień, Ten / Poprzedni miesiąc, Kalendarz (maks. 31 dni), ◀ ▶. Na rzędzie cienki jasny pasek = plan, który wtedy obowiązywał, czerwony = faktyczna praca, plus suma godzin plan / praca. Okna dalej edytujesz po dniu tygodnia (szablon tygodnia).
- Historia bez limitu: nowe czujniki `sensor.hp_hist_*` (CWU, cyrkulacja, grzałka, podgrzanie: plan i praca, 0 / 100 %, plus `hp_hist_sprezarka`) z `state_class: measurement`, więc HA trzyma ich godzinowe statystyki bez kasowania. Ostatnie ~10 dni karta bierze dokładnie z historii, starsze godzinowo ze statystyk. Historia sięga od dnia wklejenia pakietu 1.36 (wcześniej tylko to, co HA ma w zwykłej historii, ok. 10 dni). Pompa cyrkulacji nie ma czujnika pracy: jej „praca” = to, co wysterował sterownik.
- Nauka: ten sam wybór zakresu. Wykres doby: dowolny dzień z zakresu. Nowa sekcja „Moc i energia”: moc grzewcza vs moc elektryczna (średnie godzinowe) i ciepło kWh vs prąd kWh (na godzinę albo na dzień) z sumami i COP. Ciepło z liczników ciepła CO + CWU, a bez nich z mocy grzewczej (średnia × 1 h). Prąd: encja wybrana w Nauce (W / kW albo licznik kWh), bez wyboru szacunek `sensor.hp_moc_elektryczna`.
- Główna: pod „Moc grzewcza” mały kafel „Prąd” z wybranej encji; bez wyboru ukryty.
- Pakiet HA **1.36**: do zmian wyżej dochodzą `input_text.hp_energia_encja` i 9 czujników `sensor.hp_hist_*`. Nic nie usunięte.

## v1.37: jeden zakres dni dla całej Nauki, ciepło i prąd z mocy, czytelniejsze CWU (pakiet 1.37)

- Nauka: pasek zakresu (±3 dni / Dziś / Wczoraj / Ten i Poprzedni tydzień / Ten i Poprzedni miesiąc / Kalendarz do 31 dni) przyklejony u góry, jeden dla wszystkich sekcji. Przy każdej sekcji znacznik „zakres: dd.mm–dd.mm”.
- Cyrkulacja CWU i CWU G12 w Nauce: pod edytorem Pn–Nd wiersze po datach z zakresu: okna z Nauki, plan, który wtedy obowiązywał, czerwona faktyczna praca, suma godzin i znacznik ESP.
- Temperatura zewnętrzna i Prognoza vs rzeczywistość: oś po datach z zakresu (pomiar BT1 ze statystyk bez limitu dni, Open-Meteo: zwykłe API do ~90 dni wstecz, starsze z archiwum prognoz). Gdy zakres obejmuje dziś, temperatura zewnętrzna ma doklejone 2 dni prognozy.
- Doba 00–24: tydzień / miesiąc jako jedna ciągła linia dzień po dniu (bez uśredniania, żeby było widać spadki); plan CWU symulowany dzień po dniu od realnej temperatury o północy; słupki sprężarki do 7 dni na godzinę, dłużej na dobę. Dni starsze niż historia HA z godzinowych statystyk. Usunięte przyciski Dziś / Wczoraj / lista dni (zastępuje je pasek u góry).
- Moc i energia: jedna encja prądu na oba wykresy (z licznika kWh liczona też średnia moc). Gdy liczniki ciepła z pompy stoją na 0 (SMO40), ciepło liczone z mocy grzewczej.
- Krzywa grzewcza: fioletowa linia = pamięć wybrana w „Pamięciach krzywej” (z edycją na bieżąco, + obecne przesunięcie).
- Harmonogram CWU: czas poza oknami wypełniony blokiem trybu (np. Ekonomiczny, przerywana ramka, tylko podgląd). Pola nazwane jasno: przy automatyzacji CWU „Tryb CWU w taniej strefie” / „w drogiej strefie” (to samo pole co w Nauce, jedno źródło prawdy), bez automatyzacji „w oknie harmonogramu” / „poza oknem”, z opisem pod spodem.
- Znacznik ESP mówi wprost, czemu plan nie idzie do ESP (brak encji „Plan offline” = wgraj ESP v5.6, ESP offline, brak lub wyłączona automatyzacja).
- Główna: pod „Moc grzewcza” zawsze „Prąd: x kW” (encja mocy z Nauki albo szacunek „szac.”), pod „Energia dziś” nowy „Prąd dziś: x kWh”. „Energia dziś” i „CWU dziś” z całki mocy, gdy liczniki ciepła stoją.
- Kalendarz: „do” wcześniej niż „od” zamienia daty (wcześniej zwijało się do 1 dnia).
- Pakiet HA **1.37**: nowe `sensor.hp_cieplo_calka`, `hp_cieplo_cwu_calka`, `hp_prad_calka` (całki), dzienne `hp_cieplo_calka_dzis`, `hp_cieplo_cwu_calka_dzis`, `hp_prad_calka_dzis`, szablony `hp_moc_grzewcza_cwu`, `hp_moc_elektryczna_wybrana`, `hp_prad_dzis`, `hp_cieplo_cwu_dzis_razem`, `input_number.hp_prad_licznik_polnoc`, automatyzacja `hp_prad_polnoc`. Zmienione: `hp_cieplo_dzis` (całka, gdy liczniki stoją), `hp_cyrk_nauka` (sen dopiero od 21:00, wstanie po 10 min aktywności). Usunięte: wyzwalacz `zone.home` w `hp_cyrk_przelicz` (plan od niego nie zależy). Pakiet z karty: karta sama dołoży / zaktualizuje elementy. Pakiet w pliku YAML: wklej nowy plik i **pełny restart HA**.

## v1.38: moc i licznik prądu z listy, kafle prądu u góry, wybór zakresu przy każdym wykresie, plan od razu do ESP (pakiet 1.38)

- Nauka → Moc i energia: dwie listy z encji HA, nic nie wpisujesz i **nie trzeba zmieniać ID miernika**. „Moc elektryczna” = czujniki W / kW (np. `sensor.miernik_pompa_ciepla_power`), „Energia elektryczna (licznik)” = liczniki Wh / kWh. Stary jeden wybór z v1.37 działa dalej (licznik kWh wybrany w starym polu jest przenoszony).
- Główna, górny rząd: nowe kafle „Moc elektr.” (chwilowa z wybranej encji, bez wyboru szacunek pakietu z dopiskiem) i „Prąd dziś” (przyrost licznika od północy, bez licznika z mocy w czasie, z dopiskiem). Etykieta BT7 przesunięta niżej, żeby nie zasłaniała kafli. Małe kafle „Prąd” pod „Moc grzewcza” / „Energia” zastąpione kaflami u góry.
- Wykresy Nauki: przy każdym tytule własny wybór zakresu Wczoraj / Dziś / Jutro / ±3 dni / Tydzień / Miesiąc / Kalendarz (maks. 31 dni) i ◀ ▶. Zakres jest wspólny: zmiana przy jednym wykresie zmienia wszystkie (i pasek u góry). „Jutro” dodane też do paska u góry i w Harmonogramie. Dla jutra: temperatura zewnętrzna pokazuje prognozę, plan widać w Harmonogramie; wykresy porównujące z pomiarem piszą, że pomiaru jeszcze nie ma.
- Każda zmiana w Harmonogramie (okna, tryby, synchronizacja z Nauką) od razu uruchamia wysyłkę planu do ESP (automatyzacja `hp_esp_plan`); znacznik pokazuje „⏳ wysłane do ESP gg:mm, czekam na potwierdzenie”.
- Czerwony znacznik faktycznej pracy w rzędach po datach wyższy (13 px zamiast 5).
- Pakiet HA **1.38**: nowe `input_text.hp_energia_kwh_encja`. Zmienione: `sensor.hp_prad_dzis` (licznik z nowego pola), `hp_prad_polnoc` (punkt odniesienia także po zmianie wyboru licznika), `hp_esp_plan` (wyzwala się też przy zmianie 4 harmonogramów `schedule.hp_plan_*`). Nic nie usunięte.

## v1.51: strefa G12 z EMS, kafel rekuperacji (pakiet 1.49)

- **Strefa G12 z EMS:** gdy w HA jest integracja [EMS](https://github.com/voltronicpl/ems) od v0.6.68, `binary_sensor.hp_g12_tania_strefa` i `sensor.hp_g12_do_taniej` biorą strefę z `binary_sensor.ems_g12_tania_strefa`. EMS liczy ją tak jak licznik PGE: czas zimowy (CET), latem dzienna strefa 15–17, zimą 13–15, noc 22–6. Atrybut `zrodlo` w `binary_sensor.hp_g12_tania_strefa` mówi, skąd jest strefa.
- **Zapas:** bez EMS albo gdy EMS jest niedostępny, wszystko liczy się po staremu z `input_text.hp_g12_strefy`. Opcja „So–Nd cała doba tania” działa w obu przypadkach. Plan tygodnia wysyłany do ESP (`hp_esp_plan`) dalej bierze okna z `input_text.hp_g12_strefy`, bo ESP bez HA nie widzi EMS.
- **Kafel rekuperacji** pod „W domu (salon)”: temperatura pokoju, CO₂ i wilgotność z rekuperatora Compit Nano One (karta [compit-nano-one-ha](https://github.com/voltronicpl/compit-nano-one-ha), prefiks `nano_one`). Klik otwiera temperaturę pokoju. Bez encji reku kafel jest pusty. Inne ID encji ustawiasz w `entities:` kluczami `reku_t`, `reku_co2`, `reku_rh`.
- Pakiet HA **1.49**: zmienione `binary_sensor.hp_g12_tania_strefa`, `sensor.hp_g12_do_taniej`, `sensor.hp_pakiet_wersja`.
- `.gitignore` dla `__pycache__/` i `*.pyc`. Plik `tools/__pycache__/pkgspec.cpython-313.pyc` jest dalej w repo (nie usuwałem go), a gitignore nie działa na pliki już dodane. Żeby go wywalić: `git rm --cached tools/__pycache__/pkgspec.cpython-313.pyc`.

## v1.52: poprawiona ocena krzywej grzewczej (Nauka, pakiet bez zmian)

- **Cel w domu:** gdy pole „Chcę w domu” jest puste, cel = **21 °C** (było: mediana z historii, przez co krzywa wychodziła „OK” sama ze sobą, np. przy stałych 23 °C w domu).
- **Świeże dni ważą więcej:** połowa wagi co 5 dni (min. 5 %), więc to, co jest teraz, nie ginie w 60 dniach historii.
- **Sprawdzenie „teraz”:** salon teraz vs cel przy obecnej temperaturze na dworze (BT1). Różnica od 0,5 °C poprawia 2 najbliższe punkty krzywej i jest opisana w „Co przesunęło propozycję”. W nocy (poza 8–22) i gdy krzywa jest teraz obniżona, nie poprawia od „teraz”.
- **Obniżenia pomijane:** godziny, w których przesunięcie krzywej w pompie było inne niż normalne („poza oknem”, `input_number.hp_dzien_przesuniecie`, albo najczęstsze w dzień), nie wchodzą do oceny.
- **Mało danych:** zamiast „Nic wyraźnego, krzywa trzyma temperaturę” jest „Za mało danych do oceny krzywej”.
- Nadal nic nie zmienia w pompie: propozycja to tylko wykres, P1–P7 ustawiasz sam.

## v1.53: awaria prądu (pakiet 1.53, ESP v5.9)

Blok **„Awaria prądu”** na górze zakładki Harmonogram. **Domyślnie wyłączony** (`input_boolean.hp_awaria_wl`).
- **Awaria** = któraś faza sieci poniżej 180 V (`sensor.ecobss_siec_napiecie_l1/l2/l3` z [ems](https://github.com/voltronicpl/ems)) albo encje falownika `ecobss` niedostępne, przez 30 s (`binary_sensor.hp_awaria_pradu_siec`). Bez encji `ecobss` funkcja nic nie robi.
- **W trakcie awarii:** pompa w trybie **Ręczny**, ogrzewanie wył., grzałka wył., produkcja CWU wył., cyrkulacja 1/60. Automatyzacje karty (obniżenie CO, tryb CWU, CWU wg G12, koniec luksusu, cyrkulacja, grzałka, podgrzanie) czekają. Gdy pompa wraca z prądem, HA od razu znowu ją blokuje (co minutę pilnuje różnic).
- **ESP v5.9:** HA włącza w nim `switch.hydrolution_awaria_pradu_z_ha`, który usypia „Pilnuj produkcji CWU”, „Bez HA wracaj do Auto” i „Plan offline”. Bez v5.9 ESP po 5 min bez HA sam wraca do Auto.
- **Powrót:** sieć OK przez 5 min, potem czeka na tanią strefę G12 (`binary_sensor.hp_g12_tania_strefa`, która bierze strefę z EMS), chyba że odznaczysz „po powrocie prądu czekaj na tanią strefę”. Potem wraca tryb sprzed awarii (`input_text.hp_awaria_zapis`, zapisywany co minutę, gdy nie ma awarii). Przycisk **Przywróć teraz** i wyłączenie funkcji przywracają od razu.
- Na SMO40 „Produkcja CWU” (47387) może nic nie robić (nigdy nie było potwierdzone). Wtedy pompa w trybie Ręcznym może dalej grzać CWU po powrocie prądu.

## v1.54: awaria prądu po swojemu (pakiet 1.54)

W bloku „Awaria prądu” jest przycisk **⚙ Ustawienia**:
- **Napięcia faz:** lista encji (domyślnie `sensor.ecobss_siec_napiecie_l1/l2/l3` z EMS). Możesz dodawać kolejne i usuwać. „Domyślne (EMS)” wraca do L1–L3.
- **Falownik:** encja, której niedostępność znaczy awarię (domyślnie `sensor.ecobss_falownik_stan_pracy`). Wpisz `-`, jeśli nie ma być sprawdzana.
- **Tania strefa:** encja `on`/`off` (domyślnie `binary_sensor.ems_g12_tania_strefa`). Gdy jej nie ma, karta bierze strefę G12 z pakietu.
- **Próg napięcia** (domyślnie 180 V) i **opóźnienie** (domyślnie 30 s).
- **Co blokować:** Twoja lista „encja → wartość” (przełączniki on/off, selecty z opcją, liczby), do dodawania i usuwania. Domyślnie jak w v1.53: tryb pracy Ręczny, ogrzewanie wył., grzałka wył., produkcja CWU wył., cyrkulacja 1/60. Blokuje z góry na dół, po awarii przywraca od dołu wartości sprzed awarii. Lista mieści się w 255 znakach (`hydrolution_` jest zapisywane skrótem `~`).

Wszystko siedzi w pomocnikach `input_text.hp_awaria_napiecia`, `hp_awaria_falownik`, `hp_awaria_tania`, `hp_awaria_akcje`, `input_number.hp_awaria_prog`, `hp_awaria_opoznienie`. Puste = domyślne. Tania strefa do powrotu: `binary_sensor.hp_awaria_tania_strefa`.

## v1.55: Wyłącz / Włącz pompę (pakiet 1.55)

- W bloku „Awaria prądu” (zakładka Harmonogram) jest wiersz **Pompa**: **Wyłącz pompę** (z potwierdzeniem „Tak, wyłącz”), **Włącz pompę** i wybór **trybu pracy**.
- **Wyłącz** = to samo co awaria prądu: zapamiętuje stan, blokuje wg listy „Co blokować”, wstrzymuje harmonogramy karty. Nie wraca sama: tylko przyciskiem **Włącz pompę**, który przywraca zapamiętany stan. Działa też przy wyłączonej funkcji awarii.
- Na czas blokady (wyłączenie albo awaria) HA wyłącza też bezpieczniki ESP „Pilnuj produkcji CWU”, „Bez HA wracaj do Auto” i „Plan offline” (wcześniej „Pilnuj produkcji CWU” co 10 min włączał z powrotem 47387). Po włączeniu wracają (`input_text.hp_awaria_esp`).
- W czasie blokady skrypty trybu (Auto / CO / CWU / luksus / urlop) nic nie robią, a w okienku „Priorytet / tryb pracy” zmiany są zablokowane.
- Lista „Co blokować” sama wypełnia się domyślnym zestawem, gdy jest pusta. Twoje zmiany zostają.

## v1.56: naprawa pakietu, gdy „Napraw pakiet (podmień plik)” nie znajduje pliku (pakiet 1.56)

- **Pakiet z karty (tryb: card)** nie siedzi w pliku, tylko karta zakłada go przez API HA. Pasek i Diagnostyka pokazują wtedy „Zainstaluj / napraw pakiet” (co dołoży, co zaktualizuje i błędy), a nie „podmień plik”. Gdy wszystkie elementy są, a została stara wersja, ten sam przycisk ustawia wersję.
- **„Napraw pakiet (podmień plik)”** szuka pliku pakietu po treści: czyta `configuration.yaml` (czy i skąd są włączone `packages:`), przegląda `packages/` z podkatalogami i plikami o innych nazwach. Znaleziony plik: kopia starego, wgranie nowego, sprawdzenie konfiguracji, restart dopiero po kliknięciu. Nie znalazł: pokazuje, co przeszukał, a w trybie card sam uruchamia „Zainstaluj / napraw pakiet”.

## v1.62: kabel grzejny pod pompą (pakiet 1.62)

- **Zakładka Harmonogram → blok „Kabel grzejny pod pompą”** (pod „Awaria prądu”): przełącznik włącz/wyłącz (domyślnie WYŁĄCZONY), status (Wyłączone / Czuwa / Grzeje, jeszcze X / Przerwa, jeszcze X), temperatura na dworze (BT1) i stan kabla.
- **⚙ Ustawienia:** encja kabla (switch / light / input_boolean / fan, wpisujesz sam), próg (domyślnie -1 °C), czas grzania (120 min) i przerwy (60 min).
- **Pakiet robi cykl** (automatyzacja `hp_kabel_grzejny`, co minutę): poniżej progu grzeje 2 h, 1 h przerwy, w kółko. Koniec, gdy BT1 ≥ próg + 0,5 °C (histereza, żeby nie skakał przy -1). Faza i jej start są w pomocnikach (`input_select.hp_kabel_faza`, `input_datetime.hp_kabel_faza_od`), więc po restarcie HA cykl leci dalej. BT1 niedostępny: trwający cykl idzie dalej, nowy się nie zaczyna. Wyłączenie funkcji albo zmiana encji w trakcie = kabel wyłączony. Gdy funkcja czuwa (ciepło), kabla nie rusza.
- Nowe encje: `input_boolean.hp_kabel_wl`, `input_text.hp_kabel_encja`, `input_number.hp_kabel_prog / hp_kabel_grzanie / hp_kabel_przerwa`, `input_select.hp_kabel_faza`, `input_datetime.hp_kabel_faza_od`.

## v1.63: ikonka pompy ciepła (na zapas)

- Dodany folder `brand/` z ikonką (`icon.png` 256×256, `icon@2x.png` 512×512, `icon.svg`). Własna grafika: jednostka zewnętrzna z wentylatorem i falami ciepła.
- Marketplace w HA (2026.11+) na razie pokazuje ikonki tylko integracjom, więc przy karcie Dashboard ikonka się jeszcze nie pojawi. Pliki czekają, aż HA doda ikonki dla kart.
- Karta i pakiet bez zmian (pakiet dalej 1.62).

## v1.64: napis „Luksus włączony”

- W nagłówku „Tryb systemu” (nad przyciskami) pokazuje się zielony napis **Luksus włączony**, gdy w pompie działa chwilowy luksus (`select.hydrolution_podgrzanie_cwu_jednorazowe`, rejestr 48132). Znika, gdy encja wróci na „Wylaczone”.
- „Tryb CWU” na liście to osobne ustawienie (47041) i dalej pokazuje swój tryb, np. Ekonomiczny.
- Pakiet bez zmian (dalej 1.62).

## v1.65: własny tryb Urlop (pakiet 1.65)

- **Przycisk „Urlop” otwiera okienko:** temperatura w domu (10–21 °C, na start 16), wyjazd, powrót (data i godzina) i od kiedy znowu nagrzewać dom (na start 23:00 dzień przed powrotem). Fabryczny urlop pompy (48043) nie jest już używany. Domyślnie wyłączone.
- **Od wyjazdu:** ciepła woda i antylegionella wyłączone, cyrkulacja na minimum (1 min pracy / 60 min postoju), ogrzewanie dozwolone cały czas, ale na obniżonej krzywej według czujnika salonu z Nauki (korekta najwyżej co 30 min). Czujnik padł albo milczy ponad 6 h: zostaje obniżenie wyliczone przy wyjeździe.
- **Przed powrotem:** od ustawionej godziny normalne ogrzewanie, 3 h przed powrotem także woda (również w drogiej strefie) i antylegionella. O godzinie powrotu wraca wszystko jak przed wyjazdem.
- **W czasie urlopu** stoją harmonogramy i automaty CWU, cyrkulacji i obniżania CO, „W domu: Luksus” oraz bezpieczniki ESP („Pilnuj produkcji CWU”, „Bez HA wracaj do Auto”, „Plan offline”). Po urlopie same wracają. Grzałka bez zmian. ESP zostaje v5.9.
- „Auto” i „CO” kończą trwający urlop, „CWU” i „Luksus” wtedy nie działają. Awaria prądu i „Wyłącz pompę” mają pierwszeństwo, po nich urlop wraca.
- **Terminów pilnuje HA.** Po restarcie nadrabia, ale gdy HA nie działa, pompa zostaje na ostatnich ustawieniach.
- Nagłówek „Tryb systemu” pokazuje stan urlopu, a gdy pompa grzeje wodę mimo urlopu: „Uwaga: grzeje wodę!” (na SMO40 rejestr 47387 „Produkcja CWU” może nie działać).
- Nowe encje: `input_boolean.hp_urlop_wl`, `input_select.hp_urlop_faza`, `input_datetime.hp_urlop_od / hp_urlop_do / hp_urlop_grzanie_od`, `input_number.hp_urlop_temp`, `input_text.hp_urlop_czujnik / hp_urlop_zapis / hp_urlop_esp / hp_urlop_info`, automatyzacja `hp_urlop`.

## v1.66: prostsza krzywa na urlopie (pakiet 1.66)

- **Stałe obniżenie:** obecnie ustawiona temperatura („Chcę w domu” w Nauce, puste = 21 °C) minus temperatura na urlop. 5 stopni mniej = cała krzywa (przesunięcie) o 5 w dół, aż do nagrzewania przed powrotem. Najniżej −10 (granica pompy).
- **Blokada:** temperatura na urlop nie może być wyższa niż obecnie ustawiona. Pilnuje karta i pakiet, więc urlop nigdy nie podniesie krzywej.
- **Usunięte:** wyliczanie i poprawki z czujnika salonu oraz `input_text.hp_urlop_czujnik` (jeśli został w HA, nic nie robi). Nowa encja: `input_number.hp_urlop_baza`.

## Powiązane repo

- [ems](https://github.com/voltronicpl/ems) – EMS falownika. Daje strefę G12 dla pakietu (`binary_sensor.ems_g12_tania_strefa`) i uczy się zużycia pompy (Ustawienia → Historia do nauki → Pompa ciepła).
- [compit-nano-one-ha](https://github.com/voltronicpl/compit-nano-one-ha) – karta rekuperacji. Od v1.8 pokazuje temperaturę zewnętrzną z czujnika pompy (BT1).
