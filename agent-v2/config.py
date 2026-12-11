"""Jedyne miejsce ze stałymi.

Zasada nadrzędna tego pliku: **jeden limit, jedno miejsce**. Jeśli jakaś liczba
ma trafić także do promptu, prompt składa się z tej stałej (f-string), a nie
powtarza jej słownie. Poprzedni agent miał 22 pary liczb "stała w kodzie kontra
zdanie w prompcie" i nikt ich nigdy nie porównał — patrz
`archiwum/app/research/output_contract.py`.

Sufity tokenów są WYLICZANE z kontraktów, a nie wpisywane obok nich. Sufit
wpisany ręcznie obok promptu proszącego o więcej, niż się w nim mieści, uciął
odpowiedź DeepSeeka w połowie JSON-a przy pierwszym teście seryjnym.

Sekrety wyłącznie ze zmiennych środowiskowych. Wszystko inne tutaj, bo ten plik
jest w gicie, czyli jest identyczny na tym komputerze i na serwerze.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# --- ścieżki -----------------------------------------------------------------
# Wszystko względem tego pliku. Żadnych ścieżek absolutnych, żadnych backslashy.

AGENT_DIR = Path(__file__).resolve().parent
REPO_ROOT = AGENT_DIR.parent

ENV_PATH = AGENT_DIR / ".env"
DATA_DIR = AGENT_DIR / "data"
DB_PATH = DATA_DIR / "agent-v2.db"
PROMPTS_DIR = AGENT_DIR / "prompts"
ARTICLES_DIR = DATA_DIR / "articles"

# Korpus stylu. Przypięty hashem, bo to jedyna rzecz odróżniająca to konto od
# tysiąca innych — loader ma odmówić, jeśli ktoś po cichu podmieni głos, na
# który właściciel się zgodził.
#
# HASH BYL BLEDNY OD POCZATKU i zablokowal pierwsze prawdziwe napisanie
# artykulu. Plik nie byl ruszany ani razu — jeden commit w calej historii,
# ten sam bajt w bajt w gicie i na serwerze, bez znakow CR. Czyli przypieta
# wartosc nigdy nie odpowiadala zatwierdzonemu korpusowi. Ta ponizej jest
# policzona z pliku, ktory od poczatku lezy w repozytorium.
STYLE_CORPUS = PROMPTS_DIR / "styl" / "article_style_samples_v1.txt"
STYLE_CORPUS_SHA256 = "d4e4e6bf928421d6a0eed6a6cafc796807ea289b275ff1a7aced49329de6638e"
STYLE_PROFILES_DIR = REPO_ROOT / "instrukcja dla pisania artykulow"

# GDZIE NAPRAWDE LEZY PRODUKCJA. Zapamietane TERAZ, przed jakimkolwiek
# przekierowaniem, bo po przestawieniu `DATA_DIR` nie da sie juz odtworzyc,
# gdzie bylo naprawde. Wszystkie zapory nizej pytaja o TE sciezke, nie o
# biezaca wartosc `DATA_DIR`.
PRODUKCYJNY_KATALOG_DANYCH = DATA_DIR

load_dotenv(ENV_PATH)
# Zapasowo .env z katalogu głównego repozytorium: właściciel dopisał klucz
# OpenAI tam, a agent szukał go tylko u siebie i widział "BRAK". Sekret ma leżeć
# w jednym miejscu, więc zamiast kopiować go w dwa pliki, czytamy oba. Bez
# `override` — plik agenta zawsze wygrywa.
load_dotenv(REPO_ROOT / ".env", override=False)


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


# --- sekrety -----------------------------------------------------------------

ANTHROPIC_API_KEY = _env("ANTHROPIC_API_KEY")
DEEPSEEK_API_KEY = _env("DEEPSEEK_API_KEY")
OPENAI_API_KEY = _env("OPENAI_API_KEY")   # wylacznie do grafik
MIMO_API_KEY = _env("MIMO_API_KEY")       # Xiaomi MiMo — pisarz notek w E11

# Grafika do artykulu. Wybor NIE jest podyktowany cena: przy jednym obrazie na
# artykul nawet najdrozsza opcja to grosze miesiecznie, a taniej znaczy tu
# gorzej i mniej powtarzalnie. Rozmiar 1536x1024 mniej-wiecej odpowiada
# proporcjom naglowka na Substacku.
IMAGE_MODEL = "gpt-image-1.5"
IMAGE_SIZE = "1536x1024"
IMAGE_QUALITY = "high"
IMAGE_PRICE_USD = 0.04   # cennik sierpien 2026, NIEPOTWIERDZONY na fakturze
IMAGE_TIMEOUT_S = 300

# Konto na Substacku.
#
# ZE SRODOWISKA, ZEBY DALO SIE POSTAWIC DRUGIEGO AGENTA NA INNYM KONCIE.
# Druga kopia repozytorium dostaje wlasny `DATA_DIR` (liczony od polozenia
# katalogu), wiec zamek, baza, dziennik, bank i sesja rozdzielaja sie same —
# ale UCHWYT KONTA byl zaszyty w kodzie i w dwoch miejscach naraz.
#
# TO BYLA WADA NIEZALEZNA OD DRUGIEGO AGENTA: obok tej stalej stalo
# `browser.PROFIL_HANDLE` z ta sama wartoscia, uzywane do adresow PROFILU,
# podczas gdy ta sluzy adresom PUBLIKACJI. Zmiana jednego bez drugiego znaczy,
# ze agent sprawdza jeden profil, a publikuje na drugim — i nic o tym nie
# powie. Teraz jest jedno zrodlo, a `browser` je czyta.
SUBSTACK_HANDLE = _env("SUBSTACK_HANDLE", "nothingisaccidental")

# NAZWA MARKI, ktora agent widzi w promptach. Wstawiana automatycznie przez
# `stages._prompt` jako pole `{marka}` — dziewiec plikow promptow mialo ja
# wpisana w tresci, wiec drugi agent pisalby cudzym nazwiskiem.
MARKA = _env("MARKA", "Nothing Is Accidental")

# STYK — silnik tematow, 26 wrzesnia 2026 (eksperyment E6, poligon). Miejsce,
# w ktorym zwykly czlowiek spotyka AI: praca, zdrowie, szkola, pieniadze,
# prawo, codziennosc, szkody, ludzie (badania o ludziach) albo branza. Niesie go
# ZRODLO (`korpus_kanalow.STYK_ZRODLA`), a nie model; kod przepisuje go na fakt
# (`stages.styk_ze_zrodla`), tak jak `z_kanalu`. Plan i pomiar:
# `agent-v2/docs/WYBOR_TEMATOW_2026-09-26.md`.
#
# PO CO. Najlepsza notka poligonu od 5.09 (250 wyswietlen przy typowych 10-30)
# mowila o „panelu myslenia", ktory uzytkownik widzi w chatbocie; najslabsze
# (7-13) tlumaczyly wnetrze modeli. Bank byl w 70% branzowy, bo spizarnia brala
# teksty z blogow branzowych i przy niej skaut w ogole nie szuka w sieci.
STYKI = ("praca", "zdrowie", "szkola", "pieniadze", "prawo", "codziennosc",
         "szkody", "ludzie", "branza")
# KWOTA „1 Z 3 NOTEK SPOZA BRANZY". Konto wystawia trzy notki na dobe
# (`NOTE_MIX_*`), wiec to znaczy: dopoki dzis nie wyszla notka spoza `branza`,
# fakt z innym stykiem idzie na poczatek kolejki (`stages.wez_kandydatow`).
# Gdy bank takiego nie ma, jest tylko wpis w logu i idzie branza.
# Cofniecie: False.
KWOTA_SPOZA_BRANZY = True

# EKSPERYMENTY PRZEPLATANE (27.09.2026) — {nazwa zmiany: udzial notek, ktore ja
# dostaja}. Notka trafia do ramienia „on" albo „off" deterministycznie z dnia
# i numeru miejsca w dobie (`stages.ramie`), wiec obie grupy dziela te same dni,
# godziny i ten sam trend zasiegu. PUSTO = WSZYSTKO JAK ZAWSZE.
#
# PO CO. Zasieg notki spadl we wrzesniu o 55% (srednia geometryczna 26,5 ->
# 12,2 wyswietlenia tydzien do tygodnia), wiec kazde „przed i po" pokazuje
# pogorszenie niezaleznie od zmiany. Porownanie w tym samym okresie jest
# jedynym, ktore cos mowi. Moc przy ok. 3 notkach dziennie: wzrost o 50% to
# ok. 29 notek na ramie, o 25% — ok. 95. Plan i rejestr:
# `agent-v2/docs/POMIAR_I_EKSPERYMENTY_2026-09-27.md`.
# Obslugiwane: "wniosek" (etap `stages.wniosek`).
#
# Wartosc: udzial (0-1) albo {"udzial", "od", "do"} — z oknem dat eksperyment
# sam startuje i sam sie konczy. Bez konca 30% notek szloby bez wniosku az do
# czasu, gdy ktos przypomni sobie o tym wpisie.
#
# E10 — ZATWIERDZONE PRZEZ WLASCICIELA 27.09.2026: wniosek u 70% notek z banku,
# 28.09-25.10 (ok. 84 notki: 59 z wnioskiem, 25 bez; wykrywa roznice rzedu
# +-45% zasiegu wzgledem tla). Ocena ok. 29.10, gdy ostatnie notki dojrzeja
# (72 h): `python agent-v2/eksperymenty.py --pole eksperyment:wniosek`.
# Regula decyzji zapisana PRZED startem w dokumencie wyzej.
#
# E11 — PISARZ NOTEK XIAOMI MiMo V2.6 FLASH, na polecenie wlasciciela 28.09.2026
# („mozesz mu dac notki na probe, ale tylko na NIE"). Slepy test na 8 produkcyjnych
# promptach: MiMo 11:5 u dwoch sedziow Claude, wyzej we wszystkich kryteriach,
# koszt notki ~rowny (0,00066 vs 0,00057 USD), 5x wolniej. Polowa notek z banku
# (`ramie("pisarz")` — WLASNE losowanie, niezalezne od E10, wiec oba eksperymenty
# ida naraz bez mieszania). Notka z przeslania (Opus) nie bierze udzialu. Gdy MiMo
# nie napisze notki, w tym samym przebiegu pisze DeepSeek (`pisarz_zastepczy`).
# Ocena jak E10: `python agent-v2/eksperymenty.py --pole eksperyment:pisarz`.
#
# E12-E18 — ZATWIERDZONE PRZEZ WLASCICIELA 28.09.2026 („przygotuj caly test,
# zeby to dzialalo i zeby zbieralo dane"). Kazdy ma WLASNE losowanie (nazwa
# w haszu), wiec ida naraz bez mieszania. Rejestr i reguly decyzji:
# `agent-v2/docs/POMIAR_I_EKSPERYMENTY_2026-09-27.md`.
#
# `plan` + `okres_dni` = ramie z KALENDARZA, nie z losowania: okres numer k
# od `od` dostaje `plan[k % len(plan)]`. Dla tygodni (E12) to jedyny uczciwy
# uklad: szesc tygodni to za malo, zeby losowanie wyrownalo trend konta,
# a uklad ABBAAB rozklada go prawie po rowno (srednie polozenie 2,3 wobec 2,7).
#
# E12 — ILE RESTACKOW: tygodnie na przemian, „on" = 3-5 dziennie, „off" = 1-3
#   (`RESTACK_DZIENNIE_E12`). Restacki daly polowe zapisow przypisanych tresciom
#   (5 z 10). Miary tygodniowe: zapisy przypisane restackom (od 4.10 decydujaca:
#   przyrost laczny zalezy tez od kanalu wychodzacego), przyrost subskrybentow,
#   odwiedziny profilu — `eksperymenty.py --tygodnie`.
# E13 — KTO PISZE ZDANIE RESTACKA: „on" = Opus (etap `restack_opus`), „off" =
#   Flash; los po tresci ocenianej notki. Restack jest mierzony jak notka
#   (35 z 35 od 1.09 ma numer i pomiar) — `--rodzaj restack`.
# E14 — GDZIE KOMENTARZ: kazde miejsce na komentarz w przebiegu losuje „on" =
#   pod notka, „off" = pod artykulem; laczna liczba miejsc bez zmian
#   (`run.przydzial_komentarzy`). Miara: reakcje na komentarz — `--rodzaj komentarz`.
# E15 — SWIEZY CEL: „on" = najswiezszy cel do 2 h od publikacji, jesli jest;
#   startuje po E14.
# E16 — PORA NOTKI: dni na przemian (kazdy dzien tygodnia po rowno), „on" =
#   notki dopiero od trzeciego przebiegu doby (15:20-19:40 ET), „off" = jak dotad
#   (od pierwszego, 7:20 ET).
# E17 — KROTKA NOTKA: „on" = okno `KROTKA_NOTKA_SLOW` zamiast zwyklego.
#   PRZESUNIETA NA 20.10 (decyzja wlasciciela 19.10.2026 po porownaniu z drugim
#   kontem, ktorego notki sa krotsze i maja wiekszy zasieg; liczby w rejestrze
#   lokalnym). Nasze notki z 28.09-16.10 maja prawie wszystkie ponad 80 slow,
#   a zasieg niezalezny od pisarza (Opus, Flash, MiMo po ok. 10 wyswietlen), wiec
#   dlugosc jest najlepszym kandydatem. Szesc dni nakladki z E10 i E11 niczego
#   nie miesza: kazdy eksperyment losuje po wlasnej nazwie, wiec oba ich ramiona
#   dostaja tyle samo krotkich notek. Zapis: `docs/POMIAR_I_EKSPERYMENTY_2026-09-27.md`.
# E18 — PYTANIE NA KONIEC: „on" = notka konczy sie jednym prawdziwym pytaniem.
# E16 i E18 startuja po E10 i E11 (26.10), bo notek jest ok. trzech dziennie.
# 25.10.2026: E17 zakonczony (krotka notka jest zasada, `NOTE_MAX_WORDS`), a E16
# i E18 przesuniete o dwa tygodnie: od 26.10 rusza seria sledcza i cztery notki
# dziennie, ktore po dwoch tygodniach porownujemy z drugim kontem jako tlem.
# Przeplatane ramiona w tym czasie zmienialyby polowe notek, ktore oceniamy.
# E21 — PAMIEC ROZMOWCY (wlasciciel 29.09: „wprowadz jako eksperyment plus
#   monitoring"): przy rozmowie z kims, z kim byl juz kontakt (45% komentarzy),
#   „on" = prompt komentarza/odpowiedzi dostaje ostatnie wymiany z ta osoba
#   (`stages.pamiec_rozmowcy`, bez modelu), „off" = jak dotad. Los po celu.
#   Ocena i monitoring: `eksperymenty.py --pamiec`; alarm `pamiec-rozmowcow`.
EKSPERYMENTY: dict = {
    "wniosek": {"udzial": 0.7, "od": "2026-09-28", "do": "2026-10-25"},
    "pisarz": {"udzial": 0.5, "od": "2026-09-28", "do": "2026-10-25"},
    "restacki_norma": {"plan": ["on", "off", "off", "on", "on", "off"],
                       "okres_dni": 7, "od": "2026-09-29", "do": "2026-11-09"},
    "pisarz_restackow": {"udzial": 0.5, "od": "2026-09-29", "do": "2026-10-26"},
    "cel_komentarza": {"udzial": 0.5, "od": "2026-09-29", "do": "2026-10-19"},
    "swiezosc_celu": {"udzial": 0.5, "od": "2026-10-20", "do": "2026-11-09"},
    "pora_notki": {"plan": ["on", "off"], "okres_dni": 1,
                   "od": "2026-11-09", "do": "2026-12-06"},
    "krotka_notka": {"udzial": 0.5, "od": "2026-10-20", "do": "2026-10-25"},
    "pytanie_na_koncu": {"udzial": 0.5, "od": "2026-11-09", "do": "2026-12-06"},
    "pamiec_rozmowcy": {"udzial": 0.5, "od": "2026-09-29", "do": "2026-10-27"},
    # E22 — DLUGOSC NOTEK SERII (27.10.2026): ramie na CALA SERIE (los po numerze przebiegu), bo cztery notki
    # jednego sledztwa pisze jedno wywolanie. „on" = prosba o 30-60 slow, „off" = 50-110 jak dotad; w obu
    # „wskazowka, nie sufit". Powod: notki NIE maja zasiegu zalezacego od pisarza, a drugie konto ma krotsze
    # i wieksze (E17); seria jest dluzsza, bo rozkmina potrzebuje miejsca — to sprawdzamy, nie zakladamy.
    # Analiza po SERIACH (`co_dziala.py`), nie po notkach: notki jednej serii nie sa niezalezne.
    # ZAKONCZONY PRZED TERMINEM 13.11.2026 (krotka seria to zasada, jak E17 25.10): ramie „on" 12 notek,
    # mediana 81 slow, x1,34 [1,02-1,71] wobec „off" (4 notki, 115 slow); `DLUGOSC_SERII` bez ramienia = „on".
    "dlugosc_serii": {"udzial": 0.5, "od": "2026-10-29", "do": "2026-11-12"},
    # E23 — MANIERA KOMENTARZA (28.10.2026, wlasciciel: „dajmy mu dusze", konto do testow):
    # los po celu (adres). „on" = `prompts/komentarz_b.md` (sedno w pierwszym zdaniu, zwykla
    # mowa, stanowisko wobec konkretnego twierdzenia, prawdziwe pytanie PO tezie w co 4.-5.
    # komentarzu, charakter) PLUS blok „co to konto juz mowilo" (`historia_konta.py`);
    # „off" = `komentarz.md` z zasadami etapu 2 (bez pochwal na starcie, linkow i wykrzyknikow,
    # bez ram zapowiadajacych mysl). Etap 2 obowiazuje w OBU ramionach. To PACZKA: jesli wygra,
    # rozkladamy ja na skladniki. Regula decyzji zapisana z gory w
    # `docs/MANIERA_KOMENTARZY_E23_2026-10-28.md`.
    "maniera_komentarza": {"udzial": 0.5, "od": "2026-10-29", "do": "2027-02-10"},
    # E24 — WZOR RESTACKA (16.11.2026, wlasciciel: test ma ruszyc „od razu"): los po tresci ocenianej
    # notki BEZ etykiety wieku, staly przez caly eksperyment. „on" = `prompts/restack_glos.md`: wlasna mini-notka, trzy akapity po jednym zdaniu, prosba o 60 slow
    # (pierwszy wiersz zrozumialy bez oryginalu, jeden konkret z notki z imieniem autora, stanowisko
    # w pierwszej osobie), limit `RESTACK_MAX_SLOW_GLOS`; „off" = `restack.md` jak dotad (do 40 slow).
    # Powod: od 7.09 restacki drugiego konta daly 18 zapisow na 257 (7,0 na 100; 4,2-11,1), nasze
    # 1 na 136 (0,74; 0,01-4,1); autor odpowiada na 31% tamtych i 12% naszych. To PACZKA (dlugosc,
    # glos, uklad): jesli wygra, rozkladamy ja na skladniki. Regula decyzji zapisana z gory w
    # `docs/WZOR_RESTACKA_E24_2026-11-16.md`.
    "wzor_restacka": {"udzial": 0.5, "od": "2026-11-17", "do": "2026-12-28"},
    # E25 — FORMA „TRZY WIERSZE” (16.11.2026, wlasciciel: „nic nie odkladaj”): polowa notek (bez MYSL, promocji,
    # czesci serii i form dlugich) dostaje forme `NOTE_FORMS["TRZY_WIERSZE"]`. Regula z gory: przyjac, gdy iloraz
    # wyswietlen po 72 h wobec tla tygodnia >= 1,3 z przedzialem 95% ponad 1, po >= 30 notkach na ramie (ok. 3 tyg.);
    # wykryje ok. +30%. Opis: `docs/ZMIANY_2026-11-16_ANALIZA_PRZYROSTU.md`.
    "forma_trzy_wiersze": {"udzial": 0.5, "od": "2026-11-17", "do": "2026-12-28"},
    # E26 — OSTRE ZDANIE (29.11.2026, wlasciciel: „ostrzej pisac, byc kontrowersyjnym, miec swoje zdanie"): 80% notek (20% kontrola)
    # (takze MYSL; bez promocji i czesci serii) dostaje `stages.OSTRE_ZDANIE`: werdykt w pierwszym zdaniu, strona sporu,
    # najmocniejszy zarzut w jednej klauzuli, bez asekuracji; fakty bez zmian. Powod: notki drugiego konta maja
    # 0,87 odpowiedzi na notke, nasze 0,13. Regula z gory: `docs/OSTRE_ZDANIE_E26_2026-11-29.md`.
    # 6.12.2026 wlasciciel: „wszystko na ostro, ton prowokatora, yolo" — 100% notek, bez grupy kontrolnej (od tego dnia
    # eksperyment nie ma porownania; ocena tylko wobec okresu przed 30.11 i wobec pomiarow z 30.11-5.12 przy 80%).
    "ostre_zdanie": {"udzial": 1.0, "od": "2026-11-30", "do": "2027-01-10"},
}

# E12 — dobowe widelki restackow w obu ramionach (srednio 4 i 2). Widelki, nie
# stala: ta sama liczba dzien po dniu to podpis maszyny (`stages.budzet_dnia`).
RESTACK_DZIENNIE_E12 = {"on": (3, 5), "off": (1, 3)}
# E15 — „swiezy cel" to wpis mlodszy niz tyle minut.
SWIEZY_CEL_MIN = 120
# E16 — w ramieniu „on" notki wychodza od tego przebiegu doby (liczac od 1).
PORA_NOTKI_OD_PRZEBIEGU = 3
# E17 — okno krotkiej notki (obecne: `NOTE_MIN_WORDS`-`NOTE_MAX_WORDS`).
KROTKA_NOTKA_SLOW = (33, 80)

# ILE RAZY ODPISUJEMY W JEDNEJ ROZMOWIE. Rozmowa to galaz komentarzy: ten,
# ktory ja zaczal, i wszystko pod nim. Liczy `browser.nasze_odpowiedzi_w_rozmowie`
# z danych Substacka, wiec obejmuje tez rozmowy sprzed tej stalej.
#
# ZMIERZONE 26 wrzesnia 2026: pod artykulem NIA „I'd like the songwriter's
# definition of fair" jeden nasz komentarz urosl do 41 — 20 odpowiedzi NIA
# i 20 naszych, na zmiane, przez piec dni. Kazda strona sprawdzala tylko, czy
# na TE wiadomosc juz odpisala, a kazda odpowiedz drugiej byla nowa. Czlowiek
# odpisuje raz, dwa razy i odpuszcza; dwa automaty nie odpuszczaja nigdy.
#
# Rozmowa z drugim botem wlasciciela jest dozwolona — wlasciciel chce dialogu,
# nie zapetlenia — ale krotsza: jedna nasza odpowiedz, i ostatnie slowo zostaje
# po ich stronie. KONTA_SIOSTRZANE to numery uzytkownikow Substacka, po
# przecinku; domyslnie NIA (`nia1503032`). Druga kopia ustawia je w `.env`.
MAKS_ODPOWIEDZI_W_ROZMOWIE = 2
MAKS_ODPOWIEDZI_KONTU_SIOSTRZANEMU = 1
# ILE NIEUDANYCH PROB ODPOWIEDZI POD ARTYKULEM NA JEDEN KOMENTARZ (20.10.2026).
# Komentarz czeka w kazdym przebiegu, dopoki nie ma pod nim naszej odpowiedzi,
# wiec bez limitu porazka interfejsu powtarzala sie co przebieg: od 18.10
# dziewiec prob, kazda z wywolaniem modelu i przerwa rytmu. Liczy
# `browser.nieudane_odpowiedzi_pod_artykulem` (tylko obecna metoda).
MAKS_NIEUDANYCH_ODPOWIEDZI_POD_ARTYKULEM = 2
# UCHWYTY KONT SIOSTRZANYCH (publiczne nazwy na Substacku): nie obserwujemy ich i nie
# subskrybujemy w ruchu wychodzacym (`kanal.nowi_kandydaci`) — wzajemne dzialania
# botow to nie wzrost, a petla rozmow z 26.09 pokazala, jak to wyglada z zewnatrz.
UCHWYTY_SIOSTRZANE = ("nia1503032",)
KONTA_SIOSTRZANE = frozenset(
    int(x) for x in _env("KONTA_SIOSTRZANE", "547272980").replace(";", ",").split(",")
    if x.strip().isdigit())

# Czy agent ma klikac "Wylacz wykrywanie AI" przy kazdej publikacji.
# WLACZONE decyzja wlasciciela z 2026-08-15. To wybor publiczny, nie ustawienie
# techniczne, wiec nalezal do niego, a nie do kodu.
# Co to ZMIENIA: skan zwraca "nie kwalifikuje sie do wykrywania" zamiast oceny.
# Czego NIE zmienia: oswiadczenie "Jak to robie" (prompts/OSWIADCZENIE_AI.md)
# pokazuje sie tak samo, wiec pytajacy dalej dostaje nasza odpowiedz — a ta
# odpowiedz nadal nie twierdzi, ze pisal to czlowiek. Granica z ADR-018 stoi.
WYLACZ_WYKRYWANIE_AI = True

# --- tryby -------------------------------------------------------------------

DRY_RUN = _env("DRY_RUN", "false").lower() in {"1", "true", "yes"}
KILL_SWITCH = _env("KILL_SWITCH", "false").lower() in {"1", "true", "yes"}
NO_LIMIT = _env("AGENT_V2_NO_LIMIT", "0").lower() in {"1", "true", "yes"}

# Serwer bez ekranu: zamiast podlaczac sie do Chrome'a uruchomionego przez
# czlowieka, agent otwiera wlasna przegladarke bez ekranu i wklada jej zapisana
# sesje. Wlaczane zmienna, zeby ten sam kod chodzil tu i tam bez rozgalezien.
TRYB_SERWERA = _env("AGENT_V2_SERVER", "0").lower() in {"1", "true", "yes"}

# --- modele ------------------------------------------------------------------
# Podział z briefu: DeepSeek tam, gdzie błąd kosztuje jedno tanie wywołanie;
# Claude tam, gdzie błąd kosztuje cały łańcuch albo jakość tekstu.

CLAUDE = "claude-opus-5"
SONNET = "claude-sonnet-5"
# PISARZ ARTYKULOW. Fable 5.1 wyszedl 1 wrzesnia 2026 i od 3 wrzesnia pisze
# artykuly; poprzednik zostaje pod wlasna nazwa, bo pod nia stoi cala historia
# kosztow i porownan A/B z sierpnia.
#
# Sprawdzone NA ZYWO przed przestawieniem, nie po: `claude-fable-5-1` odpowiada
# (18 tokenow wejscia, 4 wyjscia). Przestawienie pisarza artykulow na
# identyfikator, ktorego nie ma, zabiloby wtorkowy artykul — a najblizszy jest
# 8 wrzesnia, wiec wyszloby to dopiero za piec dni.
FABLE_5 = "claude-fable-5"          # poprzednik, zostaje dla historii i porownan
FABLE = "claude-fable-5-1"  # najmocniejszy, dwa razy droższy od Opusa

# DEEPSEEK V4.1 FLASH, OD 10 WRZESNIA 2026. Stara nazwa `deepseek-v4-flash`
# jest u DeepSeeka juz tylko przekierowaniem: model V4 Flash wycofano, a jego
# nazwa „tymczasowo" trafia do V4.1 Flash, bez daty konca. Sprawdzone 13 wrzesnia
# na `GET /models`: lista ma DWIE pozycje, `deepseek-flash` i `deepseek-v4-pro`.
# Starej nazwy na niej nie ma, choc wywolania wciaz przechodza — czyli od trzech
# dni chodzilismy na V4.1, nie wiedzac o tym, i przestalibysmy chodzic w dniu,
# w ktorym przekierowanie zniknie. Wtedy stanelyby dziewiec etapow naraz.
DEEPSEEK = "deepseek-flash"
DEEPSEEK_V4_FLASH = "deepseek-v4-flash"  # stara nazwa: historia kosztow i rozliczen
# V4 PRO ZOSTAJE. Ogloszenie z 10 wrzesnia zapowiadalo przekierowanie tej nazwy
# na V4.1 Flash od 14 wrzesnia 04:00 UTC, ale DeepSeek sie wycofal. Cennik,
# sprawdzony 13 wrzesnia po poludniu: „In response to user demand, we have
# decided to continue providing API services for DeepSeek V4 Pro after
# September 14, 2026, with the billing method remaining unchanged". Samo
# ogloszenie z 10 wrzesnia nie zostalo poprawione — zrodla DeepSeeka mowily
# tego dnia dwie rozne rzeczy, i rozstrzyga strona, z ktorej wynika rachunek.
DEEPSEEK_PRO = "deepseek-v4-pro"

# XIAOMI MiMo V2.6 FLASH (premiera 22.09.2026) — tylko pisarz notek w E11, tylko NIE.
# API zgodne z OpenAI (`/v1/chat/completions`); szukanie w sieci jest tam platne
# osobno (5 USD / 1000) i ten kod go NIE uzywa.
MIMO = "mimo-v2.6-flash"
MIMO_BASE_URL = "https://api.xiaomimimo.com/v1"
# Myslenie jak u DeepSeeka dla notki (wylaczone) — w tym ustawieniu MiMo wygral slepy test.
MIMO_MYSLENIE: dict[str, dict[str, str]] = {"note_mimo": {"type": "disabled"}}

# --- automatyczna zamiana modeli ---------------------------------------------
# Nowe modele wchodza SAME, ale nie z ogloszenia: `nowe_modele.py` raz na dobe
# pyta dostawcow o liste, wybiera nastepce W TEJ SAMEJ RODZINIE (Opus na Opusa,
# Flash na Flasha), robi probe i dopiero wtedy zapisuje zamiane do pliku.
# Tutaj zamiany sa tylko ZASTOSOWANE — zanim zbudujemy z tych stalych routing
# i cennik, wiec reszta pliku widzi juz nowe nazwy.
#
# Testy dostaja nazwy z kodu, nigdy z pliku produkcji: sprawdzaja konkretne
# identyfikatory, a wynik testu nie moze zalezec od tego, co serwer wybral
# wczoraj.
def plik_wyboru_modeli() -> Path:
    """Sciezka stanu zamian. Funkcja, nie stala: `uzyj_katalogu_danych` przestawia
    `DATA_DIR`, a stala policzona przy imporcie zostalaby w katalogu produkcji."""
    return DATA_DIR / "wybor_modeli.json"


from model_registry import ROLE as RODZINY_ROL, in_family as _model_w_rodzinie

ROLE_MODELI = tuple(RODZINY_ROL)
MODELE_Z_KODU = {rola: globals()[rola] for rola in ROLE_MODELI}


def _wybor_modeli_z_pliku(sciezka: Path) -> dict:
    """Stan zapisany przez `nowe_modele.py`. Pusty slownik, gdy nie ma albo zepsuty."""
    import json as _json
    try:
        dane = _json.loads(Path(sciezka).read_text(encoding="utf-8"))
    except Exception:
        return {}
    return dane if isinstance(dane, dict) else {}


def zamiany_z_danych(dane: dict) -> dict[str, str]:
    """Zamiany, ktore wolno zastosowac: znana rola i nazwa o ksztalcie identyfikatora.

    Plik pisze nasz wlasny kod, ale czyta go KAZDY przebieg. Nazwa z bledem
    wpisana tutaj podmienilaby model we wszystkich etapach naraz, wiec
    przyjmujemy tylko to, co wyglada jak identyfikator modelu tego samego
    dostawcy co rola.
    """
    import re as _re
    wynik: dict[str, str] = {}
    zamiany = dane.get("zamiany") if isinstance(dane, dict) else None
    if not isinstance(zamiany, dict):
        return wynik
    for rola, wpis in zamiany.items():
        if rola not in ROLE_MODELI or not isinstance(wpis, dict):
            continue
        nowy = str(wpis.get("na") or "")
        if not _re.fullmatch(r"[a-z0-9][a-z0-9.\-]{2,79}", nowy):
            continue
        if not _model_w_rodzinie(nowy, *RODZINY_ROL[rola]):
            continue
        wynik[rola] = nowy
    return wynik


def _w_tescie_wczesnie() -> bool:
    """To samo co `_w_darmowym_tescie` nizej, ale bez wyjatku dla testow platnych.

    Potrzebne TU, zanim tamta funkcja zostanie zdefiniowana. Platne testy tez
    dostaja nazwy z kodu: sprawdzaja zachowanie konkretnego modelu.
    """
    import sys as _sys
    try:
        return "tests" in [c.lower() for c in Path(_sys.argv[0]).resolve().parts]
    except Exception:
        return False


_STAN_WYBORU = {} if _w_tescie_wczesnie() else _wybor_modeli_z_pliku(plik_wyboru_modeli())
for _rola, _nowy in zamiany_z_danych(_STAN_WYBORU).items():
    globals()[_rola] = _nowy

# Routing od 2026-09-25: Fable pisze artykuly; Flash obsluguje pozostale
# etapy tekstowe. Ustawienia rozumowania sa osobno w DEEPSEEK_MYSLENIE.
MODEL_FOR = {
    "scout": DEEPSEEK,
    "feasibility": DEEPSEEK,
    "discovery": DEEPSEEK,
    "discovery_recovery": DEEPSEEK,
    "investigation": DEEPSEEK,
    "investigation_search": DEEPSEEK,
    "investigation_extract": DEEPSEEK,
    "classify": DEEPSEEK,
    "powtorka": DEEPSEEK,
    "rozbior": DEEPSEEK,
    "parowanie": DEEPSEEK,
    "synthesis": DEEPSEEK,
    "write": FABLE,
    "review": DEEPSEEK,
    "forma": DEEPSEEK,
    "note": DEEPSEEK,
    "note_mimo": MIMO,   # E11 — ramie „on" eksperymentu `pisarz`
    "note_tani": DEEPSEEK,
    "comment": DEEPSEEK,
    "reply": DEEPSEEK,
    "bank": DEEPSEEK,
    "factcheck": DEEPSEEK,
    "naprawa": DEEPSEEK,
    "naprawa_komentarza": DEEPSEEK,
    "aktualne_modele": DEEPSEEK,
    "curiosity": DEEPSEEK,
    # RADAR I KARTA GLEBI (27.09.2026) — patrz `radar.py` i `glebia.py`.
    "radar": DEEPSEEK,
    "glebia": DEEPSEEK,
    # SLEDZTWO (27.09.2026) — patrz `sledztwo.py`.
    "nowosc": DEEPSEEK,
    # TRZY PRZESLANIA — Opus, po zywym A/B 27.09 na tym samym sledztwie:
    # Flash bez rozumowania odpisal po polsku i podal „nikt nie monitorowal"
    # jak fakt (0,0018 USD); Flash z rozumowaniem ostrozny, ale motyw plaski
    # (0,003 USD); Opus 5.5 dal hipoteze, o jaka prosil wlasciciel — test na
    # zywym internecie zamiast w piaskownicy, bo realistyczniej, a przy
    # samoregulacji ryzyko ponosza inni — z uczciwym „przeciw" (0,080 USD).
    # Dwa sledztwa na tydzien: ok. 0,7 USD miesiecznie.
    "przeslania": CLAUDE,
    # ZAPAS, GDY OPUS ODMOWI KATOW (25.10.2026). Opus 5.5 ma klasyfikatory „cyber",
    # a sledztwa bywaja o lukach i atakach (pierwsza seria: luka PHP2Shell); 27.09
    # odmowil tak artykulu. Bez zapasu sledztwo zapisywalo sie bez katow, a pamiec
    # 14 dni blokowala powrot do historii. DeepSeek z rozumowaniem: A/B 27.09 —
    # ostrozny, motyw plaski, za ok. 0,003 USD.
    "przeslania_zapas": DEEPSEEK,
    # SERIA LEKKA (25.10.2026, `sledztwo.seria_lekka`): cala seria notek jednym wywolaniem tanim
    # modelem — fakty z karty, reszta z wiedzy i osadu modelu. Flash z myslenie; zapas tez Flash.
    "seria_lekka": DEEPSEEK,
    "seria_lekka_zapas": DEEPSEEK,
    # Redaktor serii: jedno tanie wywolanie, ktore tylko WYRZUCA notki powtarzajace te sama teze.
    "seria_redakcja": DEEPSEEK,
    # Lekki tor: Flash nazywa najwyzej dwa dokumenty pierwotne, na ktorych stoi historia.
    "dokumenty_lekkie": DEEPSEEK,
    # HORYZONT: jedno wywolanie Flasha wybiera okno katalizatorow z naglowkow wielu historii.
    "rozkmina_wybor": DEEPSEEK,
    # KSIEGA ZAKLADOW (27.10.2026, `zaklady.py`): wyciag zgadywan z opublikowanych notek, sprawdzenie zakladu
    # wyszukiwarka i notka rozliczajaca — trzy tanie wywolania Flasha, bez Claude.
    "zaklady_wyciag": DEEPSEEK,
    "zaklady_sprawdzenie": DEEPSEEK,
    "zaklady_notka": DEEPSEEK,
    # PROMOCJA REPO BADAWCZEGO (11.12.2026, `promocja_repo.py`): jedna notka tygodniowo o repo wlasciciela —
    # jedno wywolanie Flasha z myslenie (+ najwyzej jedna poprawka); liczby i „we" pilnuje kod.
    "promocja_repo": DEEPSEEK,
    # TEZA ARTYKULU TYGODNIA z lekkiego sledztwa / rozkminy (27.10.2026, `sledztwo.teza_artykulu`): jedno tanie
    # wywolanie wybiera teze i numery faktow, a kod pilnuje niezaleznych zrodel pod nia.
    "teza_artykulu": DEEPSEEK,
    # KATEGORIA HISTORII PRZY WYBORZE SLEDZTWA (25.10.2026, `sledztwo.wybierz_historie`):
    # jedno krotkie wywolanie na kilka-kilkanascie naglowkow, ulamek centa.
    "kategoria_historii": DEEPSEEK,
    # DETEKTOR DUZYCH HISTORII (25.10.2026, `sledztwo.wielkie_historie`): grupuje ok. 250
    # naglowkow z 4 dni wedlug tej samej sprawy; raz na sledztwo, ulamek centa.
    "wielkie_historie": DEEPSEEK,
    # PLAN SLEDZTWA I PYTANIA CIEKAWOSCI (25.10.2026, `sledztwo.pytania_ciekawosci`,
    # `prompts/plan_sledztwa.md`): myslenie redaktora przed badaniem, raz na sledztwo. Model
    # wybiera proba porownawcza (DeepSeek Flash / Sonnet 5.5 / Opus 5.5) — patrz
    # `docs/SLEDCZY_PROJEKT_2026-10-25.md`; do jej wyniku Sonnet.
    "pytania_ciekawosci": SONNET,
    # NOTKA Z PRZESLANIA — tez Opus (`stages.notki_dnia` przelacza pisarza tylko
    # dla notki niosacej przeslanie). Podglad 27.09: Flash gubil hipoteze
    # (MOTYW konczyl pytaniem, ZA_DWA_LATA opowiadal sam incydent). Trzy rundy
    # promptu nie pomogly ponad szum; A/B pisarza na MOTYW i ZA_DWA_LATA (szesc
    # par, slepi sedziowie z materialem): dowiezienie przeslania Opus 4,50/4,33
    # wobec Flash 3,83/3,50, uczciwosc 5,00/5,00 wobec 4,50/3,83. Koszt 0,055
    # zamiast 0,004 USD za notke; ok. 6 takich notek tygodniowo = ok. 1,3 USD
    # miesiecznie. Patrz `agent-v2/docs/WNIOSEK_2026-09-27.md`.
    #
    # 25.10.2026 WIECZOREM — ZMIANA NA TANIO (polecenie wlasciciela: „ma byc ciekawe i tanie”,
    # notka nie moze kosztowac dolara ani 50 centow). Notki z przeslan (stare katy w kolejce i
    # gleboki tor) pisze teraz DeepSeek Flash z myslenie, jak cala seria lekka; Opus zostaje
    # tylko tam, gdzie liczy sie osad (`przeslania` — gleboki tor, artykul).
    "notka_przeslania": DEEPSEEK,
    # SLEDZTWO — FALA 1 (25.10.2026, kontrakt `robocze/proby_25_10/KONTRAKT_FALA1.md`,
    # spec §9 pkt 2). KAZDY cel ma tu wpis, bo `llm.call` na nieznanym celu rzuca
    # `KeyError` (`config.MODEL_FOR[purpose]`), a ogolne `except` w przebiegu
    # sledztwa po cichu puszczalo wtedy stara sciezke — oplacone etapy szly do
    # kosza bez jednej linii w logu. Pilnuje tego `tests/test_cele_modeli.py`.
    # Kanal kosztu jak u sasiadow: wywolania sledztwa ida pod `artykul_z_puli.main`
    # („artykul"), notki serii pod `stages.notki_dnia` („notka").
    #
    # Plan przy odmowie albo ucieciu Sonneta (klasyfikatory „cyber" przy historiach
    # o lukach): Flash z rozumowaniem, potem pytania stale (`sledztwo_plan`).
    "pytania_ciekawosci_zapas": DEEPSEEK,
    # Starszy redaktor: najwyzej trzy luki przed pisaniem — ocena, czego brakuje,
    # to osad, wiec Sonnet; jedno krotkie wywolanie na sledztwo.
    "krytyk_sledztwa": SONNET,
    "krytyk_sledztwa_zapas": DEEPSEEK,
    # Ksiega pytan: statusy paczkami po piec pytan; cytaty i statusy sprawdza kod.
    "ksiega": DEEPSEEK,
    # Poscig za dokumentem pierwotnym (`research.dokument`): najwyzej dwa szukania.
    "investigation_document": DEEPSEEK,
    # Jedna naprawa pierwszego zdania kata i wsadowe porownanie wnioskow serii
    # z ostatnimi 14 dniami — praca na gotowych zdaniach, bez rozumowania.
    "naglowek_naprawa": DEEPSEEK,
    "ten_sam_punkt": DEEPSEEK,
    # SPOJNOSC NOTKI SERII Z TYM, CO JUZ WYSZLO (27.10.2026, `spojnosc.py`): Flash z myslenie szuka sprzecznosci
    # miedzy nowa notka a naszymi opublikowanymi z ostatnich 21 dni; Opus 5.5 potwierdza tylko to, co Flash
    # wskazal (cytaty sprawdza kod), a przy odmowie Opusa (klasyfikatory „cyber") robi to Flash z myslenie.
    "spojnosc": DEEPSEEK,
    "spojnosc_potwierdz": CLAUDE,
    "spojnosc_potwierdz_zapas": DEEPSEEK,
    # PERSONA: zgodnosc notki z zycia z kanonem i wlasnym zapisem (13.11.2026, `persona.sprawdz_spojnosc`). POMIAR
    # pamieci, nie bramka: wynik idzie do dziennika persony i do zapisu, notka wychodzi niezaleznie od niego.
    "persona_spojnosc": DEEPSEEK,
    # PERSONA: klasyfikator pytan o nature konta (filtr wejscia v1, `persona.natura_klasyfikator`); tak/nie, bez myslenia.
    "persona_natura": DEEPSEEK,
    # NOTKI SERII Z KATOW FAKTOW TEZ PISZE OPUS 5.5 (decyzja D1 kontraktu,
    # 25.10.2026). Spec chciala tu Flasha z rozumowaniem, ale reczne czytanie prob
    # z 25.10 pokazalo, ze Flash bez rozumowania mial bledy wiernosci, ktorych
    # sprawdzenie faktow nie zlapalo, a Flash z rozumowaniem proby jeszcze nie
    # przeszedl. Osobny cel zostaje, zeby przelaczenie po probie bylo jedna linia.
    # (25.10.2026 wieczorem: j.w. — tez Flash z myslenie, bo wlasciciel chce notki za centy.)
    "notka_przeslania_fakt": DEEPSEEK,
    # Wiernosc notki serii wobec JEJ twierdzen, przed sprawdzeniem w sieci —
    # proba 25.10: „its comparison was Sonnet, not Opus" przeczylo cytowanemu
    # „the highest score of any model" i przeszlo przez weryfikacje.
    "wiernosc_notki": DEEPSEEK,
    # Poprawki zdan bez pokrycia w artykule — `stages.popraw_bez_pokrycia`.
    "naprawa_artykulu": DEEPSEEK,
    # NIESZTANDAROWY WNIOSEK przed pisaniem notki — `stages.wniosek`; model po
    # zywym A/B 27.09 (`docs/WNIOSEK_2026-09-27.md`).
    "wniosek": DEEPSEEK,
    "grafika": DEEPSEEK,
    "cele": DEEPSEEK,
    "wybor": DEEPSEEK,
    "bibliotekarz": DEEPSEEK,
    "warto_pisac": DEEPSEEK,
    "restack": DEEPSEEK,
    # E13 — zdanie restacka pisze Opus w ramieniu „on" eksperymentu
    # `pisarz_restackow` (decyzja wlasciciela 28.09.2026). Zmierzone na zywo
    # 28.09 na kopii danych: ocena Opusem 0,018 USD, Flashem 0,00023. Ocen jest
    # 6-15 na dobe (w tygodniach E12 „on" wiecej), polowa na Opusie to ok.
    # 0,05-0,15 USD na dobe, w tygodniach „on" do ok. 0,3 — przy sufcie 5 USD.
    "restack_opus": CLAUDE,
    "fedreg": DEEPSEEK,
}

DEEPSEEK_BASE_URL = "https://api.deepseek.com"
# Endpoint DeepSeeka zgodny z API Anthropic. JEDYNA droga, na ktorej V4.1 Flash
# naprawde szuka w sieci — patrz sekcja „kto NAPRAWDE szuka w sieci".
DEEPSEEK_ANTHROPIC_BASE_URL = "https://api.deepseek.com/anthropic"
NARZEDZIE_WYSZUKIWANIA_DEEPSEEK = "web_search_20250305"
# Znacznik drogi w wynikach prob wyszukiwania. Wynik zmierzony inna droga opisuje
# co innego: 13 wrzesnia Flash „nie szukal" przez `/responses`, a przez ten
# endpoint szukal — i stary wynik w pliku stanu trzymal go poza wyszukiwaniem.
DROGA_WYSZUKIWANIA_DEEPSEEK = "anthropic"

# Głębokość rozumowania DeepSeeka na /responses. Tokeny rozumowania liczą się
# do sufitu wyjścia, więc przy `high` model kończy budżet na szukaniu i nie
# zdąża napisać odpowiedzi.
#
# UWAGA, TO USTAWIENIE DZIAŁA TYLKO NA `/responses`. Trafia do `llm.py:340`
# i dotyczy wyłącznie etapów z wyszukiwaniem (curiosity, discovery, factcheck,
# aktualne_modele, reply). Etapy na `chat/completions` NIE WIDZIAŁY go nigdy —
# patrz `DEEPSEEK_MYSLENIE` niżej. Zapis w `KOSZT_2026-09-05.md` („DeepSeek ma
# jedno wspólne DEEPSEEK_EFFORT=low, już najniższe") był z tego powodu
# nieprawdziwy dla dwóch trzecich etapów.
DEEPSEEK_EFFORT = "low"

# Wspolny override etapu dla aktualnych transportow: chat i Anthropic.
# Selektor i ograniczony research artykulu; reszta bez zmian.
DEEPSEEK_EFFORT_FOR: dict[str, str] = {
    "cele": "low", "investigation": "low",
    "investigation_search": "low", "investigation_extract": "low",
    # SEDZIA BANKU — zywy test A/B 27.09.2026 na produkcyjnym banku (21 faktow,
    # ten sam prompt): domyslne rozumowanie dwa razy dalo te sama pierwsza
    # trojke i zgodnosc kolejnosci Spearmana 0,89; `low` — ta sama trojka
    # i 0,895, przy 10,5 tys. tokenow wyjscia zamiast 20-26 tys. (0,0069 USD
    # zamiast 0,012-0,016). Bez rozumowania trojka rozjechala sie calkiem
    # (0 wspolnych, 0,55) — dlatego `low`, nie wylaczenie.
    "bank": "low",
    # SPOJNOSC (27.10.2026): porownanie notki z kilkunastoma innymi to rozumowanie. Domyslna glebokosc Flasha to
    # 10-26 tys. tokenow wyjscia (pomiar sedziego banku wyzej), `low` jest tanie (ok. 0,001 USD), ale na zywych
    # probach z 27.10 lapalo subtelna sprzecznosc 1 raz na 4 (V1) wobec 2 na 4 przy `medium` z jawna metoda (V3,
    # ok. 0,003 USD; wyrazne sprzecznosci 16/16 w obu), bez fałszywych trafien na negatywach. Dokladnosc kosztuje tu groszowe sumy.
    "spojnosc": "medium", "spojnosc_potwierdz_zapas": "medium",
    "persona_spojnosc": "medium",
}

# Pamiec brzmienia z juz potwierdzonych publikacji, bez dodatkowego modelu.
PAMIEC_GLOSU_ILE = 4
PAMIEC_GLOSU_ZNAKI = 240
PAMIEC_GLOSU_OGON_BAJTY = 128 * 1024

# Notki i restacki powstaja bez dodatkowego rozumowania. Proba z 2026-09-25
# wykazala bledne uzasadnienie korekty w reply bez myslenia, wiec rozmowy
# i naprawy zachowuja rozumowanie. Parametr dociera do obu transportow.
# Selekcja nadal rozumuje, ale jej wysilek ustala DEEPSEEK_EFFORT_FOR.
# Weryfikacja zachowuje domyslna glebokosc dostawcy.
DEEPSEEK_MYSLENIE: dict[str, dict[str, str]] = {
    "discovery_recovery": {"type": "disabled"},
    # Strukturalna analiza ma jawnymi polami pokazac hipotezy i dowody.
    # Proba live: low + domyslne myslenie zuzylo caly limit 6000 tokenow
    # przed odpowiedzia. Te trzy etapy oddaja bezposrednio sprawdzalny JSON.
    "investigation": {"type": "disabled"},
    "investigation_search": {"type": "disabled"},
    "investigation_extract": {"type": "disabled"},
    "rozbior": {"type": "enabled"},
    "note": {"type": "disabled"},
    "note_tani": {"type": "disabled"},
    "comment": {"type": "enabled"},
    "reply": {"type": "enabled"},
    "restack": {"type": "disabled"},
    "naprawa": {"type": "enabled"},
    "naprawa_komentarza": {"type": "enabled"},
    # Radar i karta glebi: ustawianie naglowkow i wyciaganie cytatow. Prototyp
    # 27.09 bez rozumowania: 96 naglowkow za 0,0010 USD, karta za 0,0006 USD.
    # Kazdy cytat z karty sprawdza potem KOD, nie model (`glebia._w_tekscie`).
    "radar": {"type": "disabled"},
    "glebia": {"type": "disabled"},
    # Sledztwo: tu jest MYSLENIE, nie wyciaganie — ocena, czy laczenie zrodel
    # cos ustalilo, i hipotezy o motywie i scenariuszu. Wybor modelu po zywym
    # A/B z 27.09 (patrz `docs/SLEDZTWO_2026-09-27.md`).
    "nowosc": {"type": "enabled"},
    "przeslania": {"type": "enabled"},
    "przeslania_zapas": {"type": "enabled"},
    "seria_lekka": {"type": "enabled"},
    "notka_przeslania": {"type": "enabled"},
    "notka_przeslania_fakt": {"type": "enabled"},
    "seria_lekka_zapas": {"type": "enabled"},
    "seria_redakcja": {"type": "enabled"},
    "dokumenty_lekkie": {"type": "disabled"},
    "rozkmina_wybor": {"type": "enabled"},
    "zaklady_wyciag": {"type": "enabled"},
    "zaklady_notka": {"type": "enabled"},
    "promocja_repo": {"type": "enabled"},
    "teza_artykulu": {"type": "enabled"},
    "kategoria_historii": {"type": "disabled"},
    "wielkie_historie": {"type": "disabled"},
    # SLEDZTWO — FALA 1 (25.10.2026, kontrakt). Zapasy Sonneta MYSLA, bo zastepuja
    # osad redaktora; reszta to praca na gotowym tekscie, ktora sprawdza kod
    # (cytaty ksiegi, adresy dokumentow, liczby w zdaniu), wiec rozumowanie bylo
    # by tylko rachunkiem — proba 6.09 pokazala, ze domyslne rozumowanie na
    # `chat/completions` potrafi zjesc caly sufit przed odpowiedzia.
    "pytania_ciekawosci_zapas": {"type": "enabled"},
    "krytyk_sledztwa_zapas": {"type": "enabled"},
    "ksiega": {"type": "disabled"},
    "investigation_document": {"type": "disabled"},
    "naglowek_naprawa": {"type": "disabled"},
    "ten_sam_punkt": {"type": "disabled"},
    # Sprzecznosc to ROZUMOWANIE o dwoch tekstach, nie wyciaganie — wiec myslenie wlaczone.
    "spojnosc": {"type": "enabled"},
    "spojnosc_potwierdz": {"type": "enabled"},
    "spojnosc_potwierdz_zapas": {"type": "enabled"},
    "persona_spojnosc": {"type": "enabled"},
    "persona_natura": {"type": "disabled"},
    "wiernosc_notki": {"type": "disabled"},
    # Jak `naprawa` notek: trzeba zwazyc zdanie wobec dowodow.
    "naprawa_artykulu": {"type": "enabled"},
    # Wniosek to MYSLENIE — szukanie tego, czego nie ma w naglowku.
    "wniosek": {"type": "enabled"},
}


# TYLKO NA DRODZE BEZ SIECI (`chat/completions`) — ustawienie wygrywa tam
# z `DEEPSEEK_MYSLENIE`. Droga z wyszukiwaniem zostaje przy swoim, bo tego
# nikt nie mierzyl: szukanie DeepSeeka przez endpoint zgodny z Anthropic moze
# zachowywac sie inaczej bez rozumowania.
#
# SKAUT NA SPIZARNI — zywy test A/B 27.09.2026, ten sam prompt (8 tekstow
# spizarni, 13,4 tys. tokenow): domyslne rozumowanie 8 faktow z CZTERECH zrodel
# (trzy z jednej konferencji prasowej), 15 tys. tokenow wyjscia, 0,0111 USD;
# bez rozumowania 8 faktow z OSMIU zrodel, wszystkie adresy i 19/19 liczb
# obecne w tekscie spizarni, pole `wrong_belief` puste tam, gdzie zrodlo nie
# dokumentuje bledu (prompt wymaga dokladnie tego), 3 tys. tokenow, 0,0038 USD.
# Wszystkie fakty obu wariantow przeszly `bramka_kandydata`.
DEEPSEEK_MYSLENIE_BEZ_SIECI: dict[str, dict[str, str]] = {
    "curiosity": {"type": "disabled"},
}


def myslenie_deepseek(etap: str, siec: bool = True) -> dict[str, str] | None:
    """Kopia ustawienia thinking; None pozostawia domyslne ustawienie API.

    `siec=False` — wywolanie bez wyszukiwania; wtedy najpierw
    `DEEPSEEK_MYSLENIE_BEZ_SIECI`."""
    w = None if siec else DEEPSEEK_MYSLENIE_BEZ_SIECI.get(etap)
    w = w or DEEPSEEK_MYSLENIE.get(etap)
    return dict(w) if isinstance(w, dict) and w else None

# Tryb tani: wszystko na DeepSeeku poza dyskoveria, ktora ten jawny override
# zostawia u Claude'a. Sluzy do testowania HYDRAULIKI — czy lancuch przechodzi,
# JSON sie parsuje i zapis dziala — nie do oceny produkcyjnego tekstu Fable 5.
# Produkcyjna dyskoveria korzysta z web_search DeepSeek V4 Pro; wyjatek dotyczy
# tylko tego trybu.
CHEAP_MODE = _env("AGENT_V2_CHEAP", "0").lower() in {"1", "true", "yes"}

if CHEAP_MODE:
    MODEL_FOR = {k: (CLAUDE if k == "discovery" else DEEPSEEK) for k in MODEL_FOR}

# Podmiana samego pisarza, do porównań A/B na tej samej karcie dowodowej:
#   AGENT_V2_WRITER=claude-fable-5 python agent-v2/run.py --use-cache
_writer = _env("AGENT_V2_WRITER")
if _writer:
    MODEL_FOR["write"] = _writer

# Rysowanie nie ma nic wspolnego z trybem taniego tekstu, wiec dopisujemy je PO
# podmianach powyzej — inaczej CHEAP_MODE przestawilby generator obrazow na
# model jezykowy. Etapy bez tokenow nie maja sufitu tokenow: wpisanie tam liczby
# byloby zmyslona wartoscia w pliku, ktory ma byc jedynym zrodlem prawdy.
MODEL_FOR["obraz"] = IMAGE_MODEL
BEZ_TOKENOW = {"obraz"}

# --- cennik ------------------------------------------------------------------
# USD za milion tokenów. `verified` mówi, czy stawka została potwierdzona realnym
# rozliczeniem. Niepotwierdzonej ceny nie wolno podawać jako faktu — koszt liczony
# taką stawką jest oznaczany w bazie (`calls.price_verified = 0`).

# KLUCZEM JEST NAZWA MODELU, NIE STALA. Do 13 wrzesnia 2026 slownik byl
# zbudowany na stalych (`CLAUDE: {...}`) i przy nazwach wpisanych na sztywno
# to bylo to samo. Po automatycznej zamianie stala wskazuje nowy identyfikator,
# a wpis zbudowany na stalej dalby mu stawke poprzednika z `verified: True`,
# czyli zmyslona cene podana jako potwierdzona. Stad nazwy doslownie, a nowe
# modele dostaja stawke przez `stawka_modelu`, jawnie niepotwierdzona.
PRICING = {
    # "cache" = trafienia w cache, z cennika Anthropic (26.09.2026): 0,1 stawki
    # wejscia, 0,05 u Opusa 5.5 i 0,025 u Fable 5.1.
    "claude-opus-5": {"in": 5.00, "out": 25.00, "cache": 0.50, "verified": True},
    # OPUS 5.5 — model, na ktory `nowe_modele` przeszedl 23.09.2026. Do 26.09
    # liczony jak Opus 5 (5/25), bo nie mial wpisu; cennik Anthropic podaje
    # 4/20 i cache 0,20.
    #
    # `verified: True` OD 25.10.2026 (kontrakt fali 1 sledztwa): oficjalny cennik
    # Anthropic sprawdzony tego dnia dla Opusa 5.5, Sonneta 5.5 i Fable 5.1
    # podaje stawki stale, bez taryf pory doby — inaczej niz DeepSeek, u ktorego
    # stawka zalezy od godziny i dlatego potwierdza ja dopiero faktura. Plan i
    # katy sledztwa chodza na tych modelach, a `price_verified = 0` przy kazdym
    # ich wywolaniu robilo z calego rachunku sledztwa „szacunek" w raportach.
    "claude-opus-5-5": {"in": 4.00, "out": 20.00, "cache": 0.20, "verified": True},
    # SONNET 5 — 2/10, nie 3/15. Cennik Anthropic (26.09.2026): cena wprowadzajaca
    # zostala cena stala, a zapowiedziana na 1 wrzesnia podwyzka do 3/15 „nie
    # nastapi". Z cennika, nie z faktury.
    "claude-sonnet-5": {"in": 2.00, "out": 10.00, "cache": 0.20, "verified": False},
    # SONNET 5.5 — plan sledztwa i starszy redaktor (25.10.2026). Oficjalny cennik
    # z 25.10: 2/10, cache 0,10. Wpis byl potrzebny, bo bez niego `stawka_modelu`
    # liczyla Sonneta 5.5 stawka rodziny z cache 0,20 — dwa razy za drogo.
    "claude-sonnet-5-5": {"in": 2.00, "out": 10.00, "cache": 0.10, "verified": True},
    # FABLE 5.1 — do 25.10.2026 stawka niepotwierdzona, wpisana z ceny poprzednika.
    # Oficjalny cennik z 25.10 podaje te same 10/50 i cache 0,25 (patrz Opus 5.5).
    "claude-fable-5-1": {"in": 10.00, "out": 50.00, "cache": 0.25, "verified": True},
    "claude-fable-5": {"in": 10.00, "out": 50.00, "cache": 1.00, "verified": True},
    # STAWKI POTWIERDZONE FAKTURA (15-19 sierpnia 2026). Dziesiec wierszy
    # rozliczenia odtworzonych co do centa, wiec `verified` znaczy tu wreszcie
    # to, co powinno: rozliczone z rachunkiem, nie przepisane z cennika.
    #
    # Co bylo zle wczesniej i czemu trudno bylo to zobaczyc: mnozniki taryfy
    # wykalibrowano na WYJSCIU (0,87 x 2,28 = 1,98 — trafione co do grosza)
    # i ten sam mnoznik zastosowano do wejscia i cache. A rodzaje tokenow
    # podrozaly ROZNIE: wejscie 1,52x, wyjscie 2,28x, cache 6,07x. Skutek:
    # wejscie zawyzone o polowe, cache zanizone prawie trzykrotnie.
    #
    # "in" to stawka cache MISS; trafienia w cache licza sie osobno po "cache"
    # — dostawca podaje ich liczbe w kazdej odpowiedzi, wiec nie zgadujemy.
    "deepseek-v4-flash": {"in": 0.22, "out": 0.66, "cache": 0.007, "verified": True},
    "deepseek-v4-pro": {"in": 0.66, "out": 1.98, "cache": 0.022, "verified": True},
    # V4.1 FLASH — stawki poza szczytem z cennika DeepSeeka, obowiazujace od
    # 2026-09-10 04:00 UTC: wejscie 0,15 (miss), wyjscie 0,60, cache 0,003.
    # Szczyt dalej dwukrotnosc. Z cennika, nie z faktury, wiec `verified: False`.
    "deepseek-flash": {"in": 0.15, "out": 0.60, "cache": 0.003, "verified": False},
    # XIAOMI MiMo V2.6 FLASH — cennik zagraniczny z mimo.mi.com (28.09.2026): wejscie
    # 0,14 (miss), cache 0,0028, wyjscie 0,28; bez taryfy szczytowej. Z cennika,
    # nie z faktury. Szukanie (5 USD/1000) nieuzywane.
    "mimo-v2.6-flash": {"in": 0.14, "out": 0.28, "cache": 0.0028, "verified": False},
}

# NAJTANSZY I NAJDROZSZY WPIS KAZDEJ RODZINY — stawka dla modelu, ktorego nie ma
# w cenniku, bo wszedl automatycznie. Rodzina, nie „jakikolwiek model": nowy
# Opus kosztuje jak Opus, a nie jak Haiku. Poza rozpoznana rodzina bierzemy
# najdrozsza stawke dostawcy, bo zanizony koszt oslepia straznika budzetu,
# a zawyzony najwyzej zatrzyma przebieg wczesniej.
RODZINY_CEN = {
    "opus": "claude-opus-5", "sonnet": "claude-sonnet-5", "fable": "claude-fable-5-1",
    "flash": "deepseek-flash", "pro": "deepseek-v4-pro",
}


# CENY SPRAWDZONE PRZY ZAMIANIE MODELU — `nowe_modele` odczytuje stawke nastepcy
# z cennika dostawcy (`cennik_dostawcy`) i zapisuje ja przy zamianie. Stan czyta
# kazdy przebieg, wiec liczby przechodza te same zapory co reszta pliku: tylko
# nazwa o ksztalcie identyfikatora i liczby, ktore wygladaja na cennik.
# Zawsze `verified: False` — to cennik, nie nasza faktura.
MAKS_PODWYZKA_PRZY_ZAMIANIE = 0.25   # drozszy nastepca czeka na wlasciciela


def _ceny_zamian(stan: dict) -> dict[str, dict]:
    import re as _re
    wynik: dict[str, dict] = {}
    zamiany = stan.get("zamiany") if isinstance(stan, dict) else None
    for wpis in (zamiany.values() if isinstance(zamiany, dict) else ()):
        if not isinstance(wpis, dict) or not isinstance(wpis.get("cena"), dict):
            continue
        nazwa = str(wpis.get("na") or "")
        try:
            cena = {k: float(wpis["cena"][k]) for k in ("in", "out")}
            cena["cache"] = float(wpis["cena"].get("cache", 0.0))
        except (KeyError, TypeError, ValueError):
            continue
        if (_re.fullmatch(r"[a-z0-9][a-z0-9.\-]{2,79}", nazwa)
                and 0 < cena["in"] < cena["out"] and 0 <= cena["cache"] <= cena["in"]):
            wynik[nazwa] = {**cena, "verified": False}
    return wynik


CENY_ZAMIAN: dict[str, dict] = _ceny_zamian(_STAN_WYBORU)


def stawka_modelu(model: str) -> dict:
    """Wpis cennika dla modelu; dla nieznanego — cena sprawdzona przy zamianie,
    a gdy jej nie ma, stawka rodziny 1:1, niepotwierdzona."""
    if model in PRICING:
        return PRICING[model]
    if model in CENY_ZAMIAN:
        return CENY_ZAMIAN[model]
    nazwa = str(model).lower()
    for rodzina, wzor in RODZINY_CEN.items():
        if rodzina in nazwa and wzor.startswith("deepseek") == nazwa.startswith("deepseek"):
            return {**PRICING[wzor], "verified": False}
    wzor = "deepseek-v4-pro" if nazwa.startswith("deepseek") else "claude-fable-5-1"
    return {**PRICING[wzor], "verified": False}


# MODELE, NA KTORYCH STOI SLEDZTWO (25.10.2026, spec §9 pkt 2). Plan i krytyk
# sledztwa chodza na `SONNET`, katy i notki serii na `CLAUDE`, a obie stale
# BIORA SIE Z PLIKU (`data/wybor_modeli.json`, zamiany `nowe_modele`). Kopia
# danych do proby miala ten plik bez zamian i 25.10 proba pisala Opusem 5,
# a produkcja Opusem 5.5 — czyli proba mierzyla inny system niz ten, ktory
# wdrazamy, i nic tego nie pokazalo.
#
# SPRAWDZENIE PRZY STARCIE, NIE `assert`. Wyjatek przy imporcie `config`
# zatrzymalby KAZDY zegar bota (notki, komentarze, restacki), a nie tylko
# sledztwo — za brak zamiany w pliku. Dlatego glosna linia na stderr przy kazdym
# starcie procesu, a test (`tests/test_cele_modeli.py`) pilnuje samej reguly.
MODELE_SLEDZTWA_OD = {"CLAUDE": "claude-opus-5-5", "SONNET": "claude-sonnet-5-5"}


def modele_sledztwa_ponizej(stan: dict[str, str] | None = None) -> list[str]:
    """Opisy rol sledztwa, ktorych model jest starszy niz zalozony albo bez ceny.

    `stan` = {rola: model}; domyslnie biezace stale. Pusta lista = w porzadku.
    """
    from model_registry import version as _wersja
    stan = stan if stan is not None else {r: globals().get(r, "") for r in MODELE_SLEDZTWA_OD}
    out = []
    for rola, minimum in MODELE_SLEDZTWA_OD.items():
        model = str(stan.get(rola) or "")
        if _wersja(model) < _wersja(minimum):
            out.append("%s=%s, a sledztwo zaklada co najmniej %s" % (rola, model, minimum))
        elif model not in PRICING and model not in CENY_ZAMIAN:
            out.append("%s=%s nie ma wpisu w cenniku (liczony stawka rodziny)" % (rola, model))
    return out


if not _w_tescie_wczesnie():
    for _opis in modele_sledztwa_ponizej():
        import sys as _sys
        print("  [modele] UWAGA: %s — sprawdz `data/wybor_modeli.json`" % _opis,
              file=_sys.stderr, flush=True)

# --- taryfa szczytowa DeepSeeka -----------------------------------------------
# Od 2026-08-16 16:00 UTC DeepSeek wprowadza ceny szczytowe i pozaszczytowe:
# poza szczytem polowa ceny szczytowej. Rozniica jest ogromna — pro w szczycie
# to $3,96 za milion tokenow wyjscia wobec $1,98 poza nim.
#
# WNIOSEK DLA HARMONOGRAMU: agent ma pracowac POZA SZCZYTEM. To nie jest
# oszczedzanie na sile, tylko darmowa polowa rachunku za przesuniecie godziny.
# Stawki sprzed podwyzki z 16 sierpnia — trzymane, zeby dalo sie przeliczyc
# historie i zeby bylo widac, o ile podrozalo.
STAWKI_PRZED_PODWYZKA = {
    "deepseek-v4-flash": {"in": 0.14, "out": 0.28, "cache": 0.0028},
    "deepseek-v4-pro": {"in": 0.435, "out": 0.87, "cache": 0.003625},
}

# PRZEKIEROWANIA U DOSTAWCY: stara nazwa przyjmowana dalej, ale rozliczana po
# stawce modelu, na ktory DeepSeek ja przestawil. Od 10.09 04:00 UTC
# `deepseek-v4-flash` obsluguje V4.1 Flash po cenie Flash.
#
# `deepseek-v4-pro` TU NIE MA, i to jest poprawka tego samego dnia. Pierwsza
# wersja wpisala go z datą 14.09 04:00 UTC za ogloszeniem z 10 wrzesnia.
# DeepSeek sie z tego wycofal (patrz `DEEPSEEK_PRO`), a wpis liczylby od jutra
# etapy Pro po stawce Flash, czyli ponad CZTERY RAZY ZA TANIO — straznik
# budzetu widzialby czwarta czesc prawdziwego rachunku. Zle w te strone jest
# gorzej niz w druga: zawyzony koszt zatrzymuje przebieg, zanizony pozwala
# przebiec sufit.
PRZEKIEROWANIA_DEEPSEEK = (
    (DEEPSEEK_V4_FLASH, "2026-09-10T04:00:00+00:00", "deepseek-flash"),
)


def model_rozliczeniowy(model: str, kiedy=None) -> str:
    """Model, po ktorego stawce dostawca liczy wywolanie `model` w chwili `kiedy`."""
    from datetime import datetime, timezone

    kiedy = kiedy or datetime.now(timezone.utc)
    for stary, od, cel in PRZEKIEROWANIA_DEEPSEEK:
        if model == stary and kiedy >= datetime.fromisoformat(od):
            return cel
    return model

TARYFA_SZCZYTOWA_OD = "2026-08-16T16:00:00+00:00"
GODZINY_SZCZYTU_UTC = frozenset(range(1, 4)) | frozenset(range(6, 10))

# Mnozniki wzgledem stawek wyzej, po wejsciu nowej taryfy.
# Szczyt to DOKLADNIE dwukrotnosc bazy, jednakowo dla wejscia, wyjscia
# i cache. Sprawdzone na fakturze: 1,32/0,66, 3,96/1,98, 0,044/0,022.
MNOZNIK_SZCZYT = 2.0
MNOZNIK_POZA_SZCZYTEM = 1.0   # baza to juz stawka po podwyzce


def stawka_deepseek(model: str, kiedy=None) -> dict[str, float]:
    """Stawka DeepSeeka z uwzglednieniem pory doby po wejsciu nowej taryfy."""
    from datetime import datetime, timezone

    kiedy = kiedy or datetime.now(timezone.utc)
    rozliczany = model_rozliczeniowy(model, kiedy)
    baza = stawka_modelu(rozliczany)
    if kiedy < datetime.fromisoformat(TARYFA_SZCZYTOWA_OD) and model in STAWKI_PRZED_PODWYZKA:
        # Przed podwyzka. Zostawiamy do liczenia historii, nie do biezacych
        # wywolan — te i tak dzieja sie po tej dacie.
        stare = STAWKI_PRZED_PODWYZKA[model]
        return {"in": stare["in"], "out": stare["out"], "cache": stare["cache"],
                "szczyt": None, "verified": True, "model": model}
    szczyt = w_szczycie(kiedy)
    m = MNOZNIK_SZCZYT if szczyt else MNOZNIK_POZA_SZCZYTEM
    # CACHE TEZ. Brak tego klucza sprawial, ze `_cost` siegalo po stawke
    # wejsciowa i liczylo trafienia w cache 45 razy drozej, niz sa — a to
    # najliczniejszy rodzaj tokenow, jaki mamy.
    return {"in": round(baza["in"] * m, 6), "out": round(baza["out"] * m, 6),
            "cache": round(baza["cache"] * m, 6),
            "szczyt": szczyt,
            # POTWIERDZENIE BIERZEMY Z MODELU ROZLICZENIOWEGO. `deepseek-v4-pro`
            # ma stawke z faktury, ale od 14 wrzesnia placimy za niego stawka
            # V4.1 Flash, a ta jest dopiero z cennika.
            "verified": bool(baza["verified"]), "model": rozliczany}


def pora_na_publikacje(kiedy=None) -> tuple[bool, str]:
    """Czy teraz wolno wystawiac NOTKI — wg zegara CZYTELNIKOW, nie serwera.

    DOTYCZY WYLACZNIE NOTEK. Komentarze i odpowiedzi stoja pod CUDZYMI
    tekstami: ich widocznosc zalezy od ruchu na tamtym poscie, a nie od tego,
    czy nasza publicznosc akurat spi. Blokowanie ich oknem bylo rozszerzeniem
    reguly poza jej wlasne uzasadnienie („nowe tresci konkuruja o miejsce
    w kanale") — patrz `run.py`.

    „NAJGORSZE OKNO" PRZESTALO BYC BRAMKA 31 sierpnia 2026, decyzja
    wlasciciela („nawet za cene wypuszczania poza oknami, bo tak to do konca
    swiata bedziemy sie bawic z czekaniem na agenta i jego okno").

    ZMIERZONE TEGO DNIA, i to jest cala argumentacja: przebieg o 17:00 UTC
    wypada 13:00 ET, czyli DOKLADNIE w `WORST_NOTE_HOURS`. Blokowal sie wiec
    CODZIENNIE — jeden z pieciu przebiegow, 20% dziennej zdolnosci. Tego dnia
    znalazl DZIEWIEC celow wartych komentarza (`warte komentarza: 9/23`,
    najlepszy wynik od przestawienia konta) i nie wystawil ANI JEDNEGO.

    A sama regula stala na wlasnym zaprzeczeniu: komentarz dwa akapity nizej
    w tym pliku mowi wprost, ze NASZE WLASNE ZRODLA SIE NIE ZGADZAJA — jedno
    wskazuje 6-8 ET, drugie 15-18 ET. Egzekwowanie godzin, o ktorych sami
    piszemy, ze nie wiemy, kosztowalo nas piata czesc dnia.

    Prog snu ZOSTAJE. To jest inne twierdzenie i lepiej uzasadnione: tekst
    wrzucony, gdy publicznosc spi, traci pierwsze godziny widocznosci.
    """
    from datetime import datetime, timezone
    from zoneinfo import ZoneInfo

    kiedy = kiedy or datetime.now(timezone.utc)
    lokalnie = kiedy.astimezone(ZoneInfo(PUBLISH_TIMEZONE))
    g = lokalnie.hour
    dol, gora = OKNO_PUBLIKACJI_ET
    if not dol <= g < gora:
        return False, (f"{g:02d}:{lokalnie.minute:02d} u czytelnikow — poza oknem "
                       f"{dol}:00-{gora}:00, publicznosc spi")
    if g in WORST_NOTE_HOURS:
        # NIE BLOKUJEMY, MELDUJEMY. Zapis zostaje, zeby dalo sie pozniej
        # sprawdzic, czy notki z tych godzin faktycznie wypadaja gorzej —
        # a `wystawione` w statystykach daje juz do tego godzine.
        return True, (f"{g:02d}:{lokalnie.minute:02d} u czytelnikow"
                      f" (godzina oznaczona jako slabsza — nie blokuje)")
    return True, f"{g:02d}:{lokalnie.minute:02d} u czytelnikow"


def w_szczycie(kiedy=None) -> bool:
    """Czy teraz obowiazuje droga taryfa."""
    from datetime import datetime, timezone

    kiedy = kiedy or datetime.now(timezone.utc)
    if kiedy < datetime.fromisoformat(TARYFA_SZCZYTOWA_OD):
        return False
    # OD PONIEDZIALKU DO PIATKU. Cennik DeepSeeka, sprawdzony 13 wrzesnia 2026:
    # „Peak hours are 01:00 - 04:00 and 06:00 - 10:00 UTC, Monday through
    # Friday (all other hours are off-peak)". Bez dnia tygodnia sobota o 07:00
    # liczyla sie podwojnie.
    return kiedy.weekday() < 5 and kiedy.hour in GODZINY_SZCZYTU_UTC


# Filtrowanie dynamiczne (`_20260209`) jest na Opusie i Sonnecie 5.
WEB_SEARCH_TOOL = {
    CLAUDE: "web_search_20260209",
    SONNET: "web_search_20260209",
    # FABLE brakowalo, a to na nim chodzi pisarz. Dzis nie wybucha, bo
    # `write` nie szuka w sieci — ale jedna zmiana MODEL_FOR wystarczyla,
    # zeby dostac KeyError w SRODKU platnej sciezki, po oplaceniu
    # wczesniejszych etapow.
    FABLE: "web_search_20260209",
    FABLE_5: "web_search_20260209",
}

# Wersja narzedzia wyszukiwania dla modelu Anthropic, z galezia awaryjna.
NAJNOWSZE_WYSZUKIWANIE = "web_search_20260209"


def narzedzie_wyszukiwania(model: str) -> tuple[str, str]:
    """Nazwa narzedzia wyszukiwania i ewentualne ostrzezenie.

    Bylo `WEB_SEARCH_TOOL[model]` — czyli KeyError dla kazdego modelu
    Anthropic spoza slownika, rzucany w srodku platnego wywolania, po
    oplaceniu wszystkich wczesniejszych etapow. Wpisu dla Fable po prostu
    nie bylo, choc to na nim chodzi pisarz.

    Nieznany model dostaje najnowsza znana wersje narzedzia i GLOSNE
    ostrzezenie. Zle zgadnieta wersja narzedzia konczy sie bledem od API,
    ktory widac; KeyError w polowie platnej sciezki widac duzo gorzej.
    """
    if model in WEB_SEARCH_TOOL:
        return WEB_SEARCH_TOOL[model], ""
    return NAJNOWSZE_WYSZUKIWANIE, (
        "model %s nie ma wpisu w WEB_SEARCH_TOOL — biore %s. "
        "Dopisz go, zanim ktos zmieni MODEL_FOR."
        % (model, NAJNOWSZE_WYSZUKIWANIE))


# --- kto NAPRAWDE szuka w sieci -----------------------------------------------
# ZMIERZONE 13 WRZESNIA 2026, i to jest cale uzasadnienie tej sekcji.
#
# DROGA MA ZNACZENIE, NIE TYLKO MODEL. DeepSeek V4.1 Flash (10 wrzesnia) przez
# `/responses` z `web_search` NIE SZUKA: przy `tool_choice: auto` przepala 4000
# tokenow i nie oddaje nic, przy `required` wypisuje udawane znaczniki
# `<search_web>`. Skutek na produkcji, tabela `calls`, przed i po 10.09 04:00 UTC:
#     factcheck        170 z 238 wywolan szukalo  ->  0 z 38
#     curiosity         15 z 44                   ->  0 z 5
#     aktualne_modele    6 z 6                    ->  0 z 5
# Weryfikacja faktow przed publikacja (`stages.zweryfikuj` — notki, komentarze,
# artykuly) przez trzy dni sprawdzala tekst pamiecia modelu, a nie siecia.
#
# TEN SAM V4.1 FLASH PRZEZ ENDPOINT ZGODNY Z API ANTHROPIC SZUKA — i to znalazl
# dopiero wlasciciel pytaniem „deepseek 4.1 flash nie umie szukac w necie?".
# Dokumentacja integracji z Claude Code: „The DeepSeek API natively supports the
# Web Search feature". Zywe proby 13 wrzesnia, `DEEPSEEK_ANTHROPIC_BASE_URL`,
# narzedzie `web_search_20250305`:
#     pytanie o wydarzenie z 10.09        Flash 2 wyszukiwania, 4 s
#     weryfikacja notki z rekordem         Flash 2 wyszukiwania, 14 s, ~$0,0035
#     `stages.discovery` do artykulu       Flash 9 wyszukiwan, 8 zrodel, 28 s, $0,0124
#                                          Pro   6 wyszukiwan, 9 zrodel, 54 s, $0,041
# Dla porownania V4 Pro przez `/responses`: 17 wyszukiwan, 50 s. Nowa droga jest
# szybsza i tansza, wiec KAZDE wywolanie DeepSeeka z siecia idzie teraz przez nia
# (`llm._call_deepseek_z_siecia`).
#
# Przez jedno popoludnie zastepca byl Claude Haiku — odpadl decyzja wlasciciela
# („my nie uzywamy zadnego haiku"), a na produkcji zweryfikowal notke bez
# jednego wyszukiwania. Szczegoly: docs/MODELE_I_WYSZUKIWANIE_2026-09-13.md.
#
# DLATEGO ZDOLNOSC, NIE ETAP. `nowe_modele.py` codziennie probuje wyszukiwania na
# kazdym modelu DeepSeeka w uzyciu, TA SAMA droga co produkcja. Gdy model
# przestanie szukac, jego wywolania z siecia ida do zastepcy juz w nastepnym
# przebiegu, a nie po trzech dniach ciszy.
SZUKANIE_PADLO_OD: dict[str, str] = {}

# Modele DeepSeeka, ktorych wyszukiwanie POTWIERDZONO na zywo nowa droga.
# Nieznany DeepSeek domyslnie nie szuka, dopoki proba nie potwierdzi.
SZUKANIE_POTWIERDZONE = frozenset({"deepseek-flash", "deepseek-v4-pro"})

# Zastepca, gdy model etapu przestanie szukac: DeepSeek V4 Pro, ktory bot i tak
# ma w routingu. Tylko DeepSeek. Gdy nie szuka zaden, `llm.call` mowi to glosno.
MODEL_DO_SZUKANIA_DOMYSLNY = DEEPSEEK_PRO
MODEL_DO_SZUKANIA: dict[str, str] = {}

# Ile wyszukiwan wolno jednemu wywolaniu Claude, gdy etap chodzi na Claude
# (np. dyskoveria w trybie tanim). Bez limitu Claude robil 17, potem 31 rund.
# Ten sam limit idzie do DeepSeeka przez endpoint zgodny z API Anthropic.
MAX_SZUKAN_NA_ETAP = {"factcheck": 3, "curiosity": 3, "aktualne_modele": 4, "reply": 2,
                     "investigation_search": 3,
                     # Sprawdzenie zakladu: jeden-dwa celne zapytania o to, co sie stalo (27.10.2026).
                     "zaklady_sprawdzenie": 3,
                     # Jeden dokument pierwotny, jedno-dwa celne zapytania (25.10.2026,
                     # spec §2 etap 8): szukanie Flasha ok. 0,005 USD, cztery dokumenty.
                     "investigation_document": 2}

# SPRAWDZANIE FAKTOW W KOMENTARZACH — WYLACZONE decyzja wlasciciela 28.09.2026
# („niech tak bedzie": sprawdzamy notki i artykuly, komentarzy nie). Zmierzone
# na 7 dniach (kolumna `calls.akcja`): komentarze to 100 ze 124 sprawdzen
# i 0,40 z 0,55 USD tygodniowo; przez 4 tygodnie cale sprawdzanie obalilo 36
# zdan w 429 tekstach — drobiazgi (nazwa instytutu, cena, szczegol specyfikacji).
# Zapory komentarza (wstrzykniecie, podlogi z pamieci) dzialaja dalej.
# Odpowiedzi nie przechodzily przez `stages.zweryfikuj` nigdy.
SPRAWDZANIE_FAKTOW_KOMENTARZY = False

# Wyniki prob wyszukiwania z `nowe_modele.py`: {model: {"dziala": bool, "kiedy": iso}}.
PROBY_WYSZUKIWANIA: dict[str, dict] = {
    str(m): w for m, w in ((_STAN_WYBORU.get("wyszukiwanie") or {}).items())
    if isinstance(w, dict) and "dziala" in w and "kiedy" in w
}


def szuka_naprawde(model: str, kiedy=None) -> bool:
    """Czy wywolanie `model` z `web_search` naprawde przeszuka siec.

    Kolejnosc dowodow: swieza proba z `nowe_modele.py` (jesli pozniejsza niz
    zapisana data awarii), potem data awarii, potem rodzina. Nieznany DeepSeek
    NIE szuka, dopoki proba tego nie potwierdzi — V4.1 Flash nauczyl, ze
    nowa wersja potrafi zgubic narzedzie po cichu.
    """
    from datetime import datetime, timezone

    kiedy = kiedy or datetime.now(timezone.utc)
    padlo = SZUKANIE_PADLO_OD.get(model)
    proba = PROBY_WYSZUKIWANIA.get(model)
    # TYLKO PROBA TEJ SAMEJ DROGI, CO PRODUKCJA. Pierwsze wdrozenie nowej drogi
    # dalej trzymalo Flasha poza wyszukiwaniem, bo w `data/wybor_modeli.json`
    # lezal wynik z 13:12 zmierzony przez `/responses`: „nie wywoluje wyszukiwarki".
    if proba and proba.get("droga") != DROGA_WYSZUKIWANIA_DEEPSEEK:
        proba = None
    if proba:
        try:
            kiedy_proby = datetime.fromisoformat(str(proba["kiedy"]))
        except ValueError:
            kiedy_proby = None
        if kiedy_proby and kiedy_proby <= kiedy and (
                not padlo or kiedy_proby >= datetime.fromisoformat(padlo)):
            return bool(proba["dziala"])
    if padlo:
        return kiedy < datetime.fromisoformat(padlo)
    if model in SZUKANIE_POTWIERDZONE:
        return True
    return not str(model).startswith("deepseek")


def model_do_szukania(etap: str) -> str:
    """Kto dostaje wywolanie z siecia, gdy model etapu nie szuka."""
    return MODEL_DO_SZUKANIA.get(etap, MODEL_DO_SZUKANIA_DOMYSLNY)


def max_szukan(etap: str) -> int:
    """Limit wyszukiwan jednego wywolania Claude dla etapu."""
    return MAX_SZUKAN_NA_ETAP.get(etap, DISCOVERY_MAX_SEARCHES)

# Wyszukiwanie po stronie Anthropic: USD za 1000 zapytań.
WEB_SEARCH_USD_PER_1K = 10.00

# --- limity pieniężne --------------------------------------------------------

# SUFIT DZIENNY PODNIESIONY NA CZAS DOMYKANIA PRZEROBKI KONTA.
#
# 5,00 USD to wartosc dla NORMALNEJ pracy agenta i do niej wracamy. Zmierzone
# na czterech spokojnych dniach: 0,55 / 0,69 / 0,87 / 0,69 USD na dobe, czyli
# okolo jednej siodmej sufitu — zapas byl duzy.
#
# 25 sierpnia przerobka konta na tematy o AI wymagala wielokrotnych przebiegow
# testowych i sufit zostal dotkniety: 5,39 USD, z czego 3,04 na samo pisanie
# (cztery artykuly, bo trzy razy znajdowalem wade i puszczalem od nowa).
# Wlasciciel autoryzowal na te prace 10 USD wprost, wiec sufit rowna sie tej
# kwocie — nie wiecej.
#
# PO ZAKONCZENIU PRZEROBKI WRACA 5,00. To nie jest nowa norma, tylko okno.
#
# OKNO ZAMKNIETE 25 sierpnia o 21:40 UTC. Dzien testowy zamknal sie na 7,40 USD
# przy autoryzowanych 10 — artykul, dwie notki, cztery komentarze, dziesiec
# polubien, restack i subskrypcja zmiescily sie w tej kwocie. O 00:04 UTC timer
# odpala przebieg BEZ NADZORU, a sufit 10 USD byl zgoda na jeden dzien pracy
# przy wlascicielu, nie stala swoboda dla nocnych przebiegow. Normalna doba
# kosztuje 0,69–0,87 USD, wiec 5,00 zostawia ponad pieciokrotny zapas.
# OKNO OTWARTE PONOWNIE 30 sierpnia — I SAMO SIE ZAMYKA.
#
# Dzien audytu segmentu tematow zjadl 3,87 USD do poludnia, z czego wiekszosc na
# MOJE przebiegi sprawdzajace: trzy przejscia sciezki artykulu, dwa pelne
# przebiegi szukania ciekawostek, cztery rankingi banku, skaut. To nie jest
# produkcja konta — to jest praca nad kodem, ktora akurat kosztuje przez API.
#
# Wlasciciel: „zwieksz budzet na dzis do 10 albo nie licz budzetu do testow, to
# cos osobnego". Ma racje co do zasady i wlasciwa odpowiedzia jest OSOBNY TOR
# TESTOWY, a nie wieksza liczba — bo wieksza liczba wroci jutro jako ten sam
# problem. Tor powstaje osobno; to tutaj ratuje dzisiejszy przebieg.
#
# DATA, NIE PRZELACZNIK. Poprzednim razem sufit 10 USD zostal wlaczony na dzien
# pracy przy wlascicielu i trzeba go bylo pamietac wylaczyc — a o 00:04 timer
# odpala przebieg BEZ NADZORU. Tym razem podniesienie WYGASA SAMO: jutro plik
# jest ten sam, a sufit z powrotem 5,00, bez niczyjej pamieci.
import datetime as _dt_sufit  # noqa: E402
_DZIS_UTC = _dt_sufit.datetime.now(_dt_sufit.timezone.utc).strftime("%Y-%m-%d")
SUFIT_PODNIESIONY_NA = "2026-08-30"
# DAILY_LIMIT_USD JEST USTAWIANE NIZEJ, za `sufit_dnia` — bo od 6 wrzesnia
# 2026 liczy sie z sufitu miesiecznego, a ten jest funkcja zdefiniowana
# dalej w tym pliku. Nazwa i znaczenie bez zmian: „ile wolno wydac DZIS".
#
# Do 6 wrzesnia stalo tu na sztywno 5,00. Dla wrzesniowych 150 USD pasowalo
# PRZYPADKIEM (5 x 30 = 150); dla pazdziernikowych 40 USD byloby trzy i pol
# raza za luzne.


def sufit_dnia(dzien: str) -> float:
    """Sufit obowiazujacy W TYM DNIU, nie dzisiaj.

    `DAILY_LIMIT_USD` mowi o DZISIAJ i to jest poprawne dla egzekwowania.
    Ale alarm kosztu patrzy takze na WCZORAJ — a wczoraj sufit mogl byc inny.

    Zmierzone 31 sierpnia: alarm doniosl „Wczoraj wydane $7.22 przy dziennym
    suficie $5.0". Wczorajszy sufit wynosil DZIESIEC (podniesiony na jeden
    dzien pracy przy wlascicielu), wiec zaden sufit nie zostal przekroczony —
    alarm porownal wczorajszy wydatek z dzisiejsza wartoscia stalej.

    Falszywy alarm uczy ignorowac alarmy, a ten akurat ma pilnowac pieniedzy.
    """
    if str(dzien)[:10] == SUFIT_PODNIESIONY_NA:
        return 10.00
    return _sufit_dobowy_z_miesiecznego(str(dzien)[:10])


def _sufit_dobowy_z_miesiecznego(dzis: str) -> float:
    """Sufit dobowy LICZONY Z MIESIECZNEGO, a nie wpisany na sztywno.

    CO BYLO ZLE, znalezione 6 wrzesnia 2026. `DAILY_LIMIT_USD` i `sufit_dnia`
    oddawaly stale 5,00 USD, bez zwiazku z sufitem miesiecznym. Na wrzesien
    pasowalo przypadkiem: 5 x 30 = 150, czyli dokladnie tyle, ile wynosi
    podwyzka.

    OD 1 PAZDZIERNIKA SUFIT MIESIECZNY WRACA DO 40 USD, czyli 1,33 na dobe —
    a dobowy zostalby na 5,00. Trzy i pol raza za luzno. Miesiac dalby sie
    wypalic w osiem dni, a jedyna zapora bylby sufit miesieczny, czyli dopiero
    PO fakcie: przebieg, ktory go przekroczy, i tak juz zaplacil.

    Podstawa: miesieczny przez liczbe dni TEGO miesiaca, razy 1,6. Wydatek nie
    rozklada sie rowno — wtorek z artykulem kosztuje wielokrotnosc zwyklej
    doby, a sufit dobowy ma zatrzymywac UCIECZKE, nie normalna nierownosc.

    DWA OGRANICZENIA, oba postawione swiadomie:

    NIGDY WYZEJ NIZ 5,00 — czyli nigdy luzniej, niz bylo. Wrzesniowa podwyzka
    do 150 USD dalaby z tego wzoru 8,00 na dobe, a wlasciciel prosil o wiekszy
    sufit MIESIECZNY, nie o luzniejsze doby. Ta poprawka ma zaciskac
    pazdziernik, a nie rozluzniac wrzesien.

    NIGDY NIZEJ NIZ NA JEDEN DZIEN Z ARTYKULEM. Sam przebieg artykulu ma sufit
    `RUN_LIMIT_ARTYKUL_USD`, a wtorek to artykul PLUS zwykla doba notek
    (zmierzone: okolo 1,05 USD). Pazdziernikowe 40/31 x 1,6 = 2,06 zabiloby
    wtorek co tydzien — sufit dobowy odmawia PRZED wywolaniem, wiec artykul
    nie powstalby wcale.
    """
    import calendar
    from datetime import datetime, timezone
    try:
        rok, miesiac = int(dzis[:4]), int(dzis[5:7])
    except (ValueError, IndexError):
        teraz = datetime.now(timezone.utc)
        rok, miesiac = teraz.year, teraz.month
    dni = calendar.monthrange(rok, miesiac)[1]
    z_miesiaca = sufit_miesieczny(dzis) / dni * 1.6
    na_artykul = RUN_LIMIT_ARTYKUL_USD + 1.00
    return round(min(5.00, max(z_miesiaca, na_artykul)), 2)


# SUFIT TORU TESTOWEGO — osobny od produkcyjnego i CELOWO NIE NIESKONCZONY.
#
# Wlasciciel: „nie licz budzetu do testow, to cos osobnego". Zgoda co do
# rozdzialu, ale „nie licz" i „bez granic" to dwie rozne rzeczy. Przebieg
# sprawdzajacy w petli potrafi wydac wiecej niz caly dzien pracy konta — a
# pomylka w skrypcie doraznym jest ZNACZNIE bardziej prawdopodobna niz w
# kodzie, ktory przeszedl testy.
#
# Trzy dolary to okolo dwudziestu pelnych przebiegow szukania ciekawostek albo
# ponad stu rankingow banku. Na dzien pracy nad kodem starczy z zapasem, a
# przy petli bez wyjscia strata konczy sie na kwocie, ktora nie boli.
TEST_LIMIT_USD = 3.00


def _env_float(nazwa: str, domyslnie: float) -> float:
    """Liczba ze srodowiska, z bezpiecznym powrotem do wartosci domyslnej.

    Pusta albo popsuta wartosc ma znaczyc „zostaw jak jest", a NIE zero:
    `MONTHLY_LIMIT_USD=` w `.env` z literowka nie moze uciszyc konta na caly
    miesiac. Ujemne tez odrzucamy — sufit ponizej zera zatrzymalby pierwsze
    platne wywolanie.
    """
    surowe = _env(nazwa)
    if not surowe:
        return domyslnie
    try:
        w = float(surowe.replace(",", "."))
    except ValueError:
        print("  [config] %s=%r nie jest liczba — zostawiam %s"
              % (nazwa, surowe, domyslnie), flush=True)
        return domyslnie
    if w < 0:
        print("  [config] %s=%r jest ujemne — zostawiam %s"
              % (nazwa, surowe, domyslnie), flush=True)
        return domyslnie
    return w


# SUFIT MIESIECZNY ZE SRODOWISKA — zeby druga kopia repozytorium (drugi agent,
# inne konto Substacka) mogla miec wlasny, bez zmiany KODU. Bez tego dwie
# kopie znaczylyby dwie galezie do utrzymania.
#
# WAZNE PRZY DRUGIM AGENCIE: te sufity sa PER KOPIA, nie per karta — patrz
# `sufit_miesieczny`. Dwaj agenci z ta sama wartoscia to DWA RAZY tyle
# pieniedzy, a nie ta sama kwota podzielona na dwoje.
MONTHLY_LIMIT_USD = _env_float("MONTHLY_LIMIT_USD", 40.00)

# PODWYZSZENIE NA WRZESIEN 2026 — I WYGASA SAMO.
#
# DLACZEGO. 5 wrzesnia 2026 pomiar pokazal, ze przy tempie tego miesiaca sufit
# 40 USD padnie okolo 15.-20. dnia, a `BudgetExceeded` leci twardo przed
# KAZDYM platnym wywolaniem — konto zamilkloby do konca miesiaca. Rozklad:
#
#     wrzesien, 5 dni:  13,11 USD
#        konto:          9,85  ->  1,97/dobe  ->  59 USD/miesiac
#        sprawdzanie:    3,26  (25%)
#
# Wlasciciel podniosl sufit do 150 USD WYLACZNIE na wrzesien, bo w tym
# miesiacu duzo sprawdzalismy. Od pazdziernika wraca 40.
#
# DATA, NIE PAMIEC. Gdyby to bylo zwykle podniesienie `MONTHLY_LIMIT_USD`,
# powrot zalezalby od tego, czy ktos o nim pamieta 1 pazdziernika. Tu
# podwyzka konczy sie z kalendarza: po `PODWYZKA_DO` funkcja oddaje bazowy
# sufit i nikt nie musi nic robic.
# TAKZE ZE SRODOWISKA, i to jest wazniejsze, niz wyglada. Ta podwyzka byla
# decyzja wlasciciela O TYM KONCIE, bo w tym miesiacu duzo sprawdzalismy.
# Gdyby zostala stala, DRUGI agent na innym koncie odziedziczylby sufit
# 150 USD do 30 wrzesnia, nie prosiwszy o niego i nie majac powodu.
# Druga kopia ustawia sobie `PODWYZKA_MIESIECZNA_USD=0` i dostaje swoj bazowy.
PODWYZKA_MIESIECZNA_USD = _env_float("PODWYZKA_MIESIECZNA_USD", 150.00)
PODWYZKA_DO = _env("PODWYZKA_DO", "2026-09-30")


def sufit_miesieczny(dzis: str | None = None) -> float:
    """Sufit miesieczny na DZIS. Po `PODWYZKA_DO` znowu bazowy.

    `dzis` w formacie YYYY-MM-DD; bez niego bierzemy date z zegara UTC.

    UWAGA PRZY DRUGIM AGENCIE: TEN SUFIT JEST PER KOPIA, NIE PER KARTA.
    Wydatki liczy `llm._preflight` przez `db.spent_usd(conn, ...)`, czyli
    z WLASNEJ bazy danej kopii repozytorium. DWAJ AGENCI na jednym serwerze
    maja wiec DWA PELNE SUFITY: kazdy uzna, ze ma cale 40 (albo 150) dolarow,
    i zaden nie zobaczy wydatkow drugiego. Rachunek wychodzi z jednej karty,
    wiec faktyczny sufit sie PODWAJA — po cichu, bez zadnego ostrzezenia
    w logu.

    Jesli stawiasz druga kopie: ustaw obu suma, ktora ma sens RAZEM
    (`MONTHLY_LIMIT_USD` w `.env` kazdej kopii), a nie te sama wartosc dwa
    razy. Wspolne liczenie wymagaloby wspolnej bazy i tego tu nie ma.
    """
    if dzis is None:
        from datetime import datetime, timezone
        dzis = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if dzis <= PODWYZKA_DO:
        return max(MONTHLY_LIMIT_USD, PODWYZKA_MIESIECZNA_USD)
    return MONTHLY_LIMIT_USD


# Sufit na JEDEN przebieg. Działa ZAWSZE, także przy AGENT_V2_NO_LIMIT=1.
# „Bez limitu na budowę" miało znaczyć „nie blokuj eksperymentów", a nie
# „pozwól jednemu przebiegowi kosztować 2 USD". Przebieg 16 kosztował $1,92,
# z czego $1,33 poszło na 31 niepotrzebnych rund wyszukiwania.
# Ponowienia TYLKO bledow przejsciowych (zerwana siec, przekroczony czas, 429,
# 5xx). Bledy trwale — odmowa, zly klucz, przekroczony budzet, uciecie na suficie
# — nie sa ponawiane, bo powtorza sie identycznie i tylko koszruja.
PONOWIENIA = 2
PONOWIENIE_ODSTEP_S = 8

# BEZPIECZNIK DOSTAWCY (2.10.2026, decyzja wlasciciela: „napraw, zeby sie nie
# powtorzylo"). 1.10 od 19:35 do 21:55 UTC DeepSeek przyjmowal zapytania i nie
# odpowiadal: przy przeciazeniu wysyla puste linie podtrzymania, wiec limit
# odczytu httpx (`timeout_for`, do 300 s) nigdy nie strzelal — kazde wywolanie
# wisialo ~15 min i konczylo sie `KeyError: 'choices'`. Przebieg 343 zrobil
# 6 takich wywolan i zabil go systemd (SIGTERM); NIA tak samo.
#   - TERMIN CALKOWITY jednej proby: `TERMIN_CALKOWITY_RAZY` x `timeout_for`,
#     liczony zegarem, niezaleznie od pustych linii (`llm._z_terminem`);
#   - ZAWIESZENIE = nieudana proba po przekroczonym czasie albo dluzsza niz
#     `PROG_ZAWIESZENIA_S`; po `ZAWIESZEN_DO_WYLACZENIA` z rzedu u jednego
#     dostawcy przebieg do konca go nie wola (`llm.DostawcaWylaczony`), a reszta
#     pracy (inni dostawcy, polubienia, pomiar) idzie dalej.
TERMIN_CALKOWITY_RAZY = 2
PROG_ZAWIESZENIA_S = 120
ZAWIESZEN_DO_WYLACZENIA = 2

RUN_LIMIT_USD = 1.60

# OSOBNY SUFIT DLA TORU ARTYKULU — jedna liczba byla za ciasna dla artykulu
# i za luzna dla notek.
#
# ZMIERZONE NA PRODUKCJI: przebieg artykulu 106 kosztowal 1,394 USD, a przebieg
# 77 — 1,5918 USD. Przy suficie 1,60 ten drugi minal sie z nim o OSIEM
# TYSIECZNYCH dolara. `config` opisuje koszt artykulu jako 1,4-2,1 USD, wiec
# gorna polowa tego pasma NIE MIESCI SIE pod sufitem wcale.
#
# Co sie dzieje po przekroczeniu: `llm.py` podnosi `BudgetExceeded`, a przebieg
# ginie PO pisaniu, ktore samo kosztuje 0,76 USD — na recenzji, formie albo
# sprawdzeniu faktow. Tekst laduje w `artykuly-przerwane/` i nie wychodzi.
# Czyli placimy najdrozsza czesc i zostajemy bez artykulu na tydzien.
#
# 2,20 to gorna granica zapisanego pasma plus zapas. Nie wiecej: przy suficie
# miesiecznym 40 USD od pazdziernika cztery artykuly po 2,20 to juz 22% miesiaca.
RUN_LIMIT_ARTYKUL_USD = 2.20


# DOPIERO TU. `sufit_dnia` siega po `sufit_miesieczny` ORAZ po
# `RUN_LIMIT_ARTYKUL_USD`, wiec przypisanie musi stac za obiema. Przesuwalem je
# w tej sesji DWA RAZY, za kazdym razem po `NameError` przy imporcie `config` —
# a `config`, ktory sie nie importuje, zatrzymuje calego bota. Kolejnosci
# pilnuje `test_sufit_dobowy_z_miesiecznego.py`.
DAILY_LIMIT_USD = sufit_dnia(_DZIS_UTC)


def sufit_przebiegu(etap: str | None) -> float:
    """Ktory sufit obowiazuje przebieg o tym etapie.

    OSOBNA FUNKCJA, A NIE DWIE LINIE W `llm._preflight` — i to nie jest
    kosmetyka. Test tej reguly musial inaczej wolac caly `_preflight`, ktory po
    drodze sprawdza jeszcze zapore „darmowy test nie placi". Ta zapora jest
    zwolniona przy `DRY_RUN`, wiec test PRZECHODZIL na maszynie z wlaczonym
    `DRY_RUN` i PADAL na serwerze — czyli mierzyl srodowisko, nie regule.
    To trzeci taki test w tej sesji.

    Nieznany etap dostaje sufit OSTROZNIEJSZY. Nowy tor nie ma dziedziczyc
    najluzniejszej liczby przez samo to, ze nikt o nim nie pomyslal.
    """
    return (RUN_LIMIT_ARTYKUL_USD if "artykul" in str(etap or "")
            else RUN_LIMIT_USD)

# =============================================================================
# KONTRAKTY — ile czego prosimy. Sufity tokenów liczą się z tych liczb niżej.
# =============================================================================

# --- skaut i różnorodność ----------------------------------------------------
TOPIC_COUNT = 6
DIVERSITY_LOOKBACK = 5

# --- dyskoveria --------------------------------------------------------------
# 10, nie 6. Odsiew przy pobieraniu jest brutalny: martwe adresy (404), blokady
# botów i strony bez treści potrafią zjeść pięć z sześciu źródeł. Przy sześciu
# znalezionych został raz jeden użyteczny dokument i artykuł stanął na nim
# samym. DeepSeek jest tani, więc szukamy szerzej.
DISCOVERY_MAX_RESULTS = 10
# Zmierzone na jednym trudnym temacie (szpara pod drzwiami kabiny):
#   31 rund -> 7 organizacji, 6 pierwotnych, $1,33  (bez limitu, przeciek)
#    6 rund -> 1 organizacja,  0 pierwotnych, $0,53  (za mało, temat nie wyszedł)
# Koszt krańcowy ~$0,09 za rundę, bo każda przesyła całą rozmowę od nowa.
# Przy suficie $1,60 na przebieg dyskoveria może wziąć ~$0,8.
DISCOVERY_MAX_SEARCHES = 8
# Ponizej tylu POBRANYCH zrodel uruchamiamy druga runde dyskoverii, zanim tekst
# pojdzie do pisarza. Prog z danych, nie z przeczucia: artykuly, ktore wyszly
# dobrze, mialy 6-7 pobranych zrodel; ten, ktory wyszedl najcienszy i z jedynym
# faktem bez pokrycia, mial trzy. Czworka lapie tamten przypadek, a nie rusza
# artykulu o autobusie (cztery zrodla, zero uwag z bramek).
# Ile znakow preambuly czytamy. Najgestszy dokument z pomiaru mial 519 tys.
# znakow, a uzasadnienie siedzi na poczatku — dalej ida zalaczniki i tabele.
FEDREG_MAX_ZNAKOW = 60_000

MIN_ZRODEL_DO_PISANIA = 4

MIN_PRIMARY_SOURCES = 2  # wymóg właściciela: w korpusie ≥2 dokumenty pierwotne
MIN_WHY_SOURCES = 2  # ≥2 źródła mówiące DLACZEGO, nie tylko treść reguły

# Dogrywka reporterska korzysta z juz oplaconych fragmentow. Maksymalnie dwie
# rundy, po trzy nowe dokumenty; analiza tylko luk, nie ponowny pelny research.
RESEARCH_ENABLED = True
RESEARCH_MAX_ROUNDS = 2
RESEARCH_MAX_NEW_SOURCES = 3
RESEARCH_MAX_QUESTIONS = 4
RESEARCH_MAX_HYPOTHESES = 3
RESEARCH_MAX_INPUT_CHARS = 60_000
RESEARCH_MAX_DOC_CHARS = 18_000
RESEARCH_MAX_EXCERPTS = 5
RESEARCH_MAX_QUOTE_CHARS = 700
RESEARCH_CACHE_HOURS = 24
# Prog zatrzymania przed NASTEPNYM wywolaniem, nie gwarancja kwoty faktury:
# ostatnie wywolanie i niepotwierdzone stawki moga przekroczyc ten szacunek.
RESEARCH_STOP_USD = 0.15

# Hosty, które serwują automatom CAPTCHA albo są płatne. Nie omijamy blokad —
# wykrywamy je i nie marnujemy na nie zapytań.
BLOCKED_HOSTS = (
    "federalregister.gov", "regulations.gov", "congress.gov", "ecfr.gov",
    "sciencedirect.com", "tandfonline.com", "academia.edu", "researchgate.net",
)

# --- klasyfikacja ------------------------------------------------------------
CLASSIFY_MAX_INPUT_CHARS = 90_000
CLASSIFY_MAX_EXCERPTS = 12
CLASSIFY_MAX_EXCERPT_CHARS = 700

# --- karta dowodowa ----------------------------------------------------------
CARD_MIN_CONFIRMED = 5
CARD_MAX_CONFIRMED = 8
# KARTA SLEDZTWA: SZESNASCIE (25.10.2026, spec §9 pkt 6). Sufit osmiu byl
# osiagany w kazdej probie sledztwa tego dnia, a seria do szesciu notek potrzebuje
# twierdzen rdzeniowych na kazda notke osobno. Artykul z puli zostaje przy osmiu
# (`stages.synthesis(..., tryb="artykul")`).
CARD_MAX_CONFIRMED_SLEDZTWO = 16
# Glosy ludzi w karcie sledztwa — osobna lista, nie twierdzenia (spec §2 etap 13).
CARD_MAX_GLOSOW = 4
CARD_MAX_UNCERTAIN = 3
CARD_MAX_CONTRADICTIONS = 3
CARD_MIN_NUMBERS = 3
CARD_MAX_NUMBERS = 8
CARD_MAX_CLAIM_CHARS = 240

# --- długość artykułu --------------------------------------------------------
# Wyprowadzone z dwóch tekstów, które właściciel uznał za dobre:
# ARTYKUL_DRAFT.md = 1048 słów / 62 zdania, ARTYKUL_DRAFT_2.md = 1101 słów / 58 zdań.
# Cel idzie do promptu pisarza. Długość NIE blokuje artykułu — jest notatką,
# bo na starym agencie nie złapała nic, a blokowała.

# Zmierzone na dziewięciu artykułach: przy „cel 1075, zakres 950-1250" model
# kotwiczył się przy górnej granicy (średnia 1212). Sufit obniżony, a prompt
# mówi teraz wprost, że 1075 to cel, nie podłoga.
# DLUGOSC SKALOWANA DO MATERIALU, nie stala.
#
# Bylo `TARGET_WORDS = 1075` przy `MIN_WORDS = 950`, wiec pisarz MUSIAL napisac
# tysiac slow z czegokolwiek dostal. Artykul o symbolu otwartego sloiczka dostal
# material na trzysta i wypelnil reszte: ten sam mechanizm trzy razy, trzy
# akapity o tym, czego dowody nie mowia, i opowiesc o wlasnym researchu.
#
# Teraz odsiew ocenia, czy temat ma DRUGI AKT, a dlugosc idzie za ta ocena.
# Waski temat nie jest odrzucany — dostaje krotsza forme, i to jest w porzadku.
DLUGOSC_WG_GLEBOKOSCI = {
    # drugi mechanizm albo ta sama rzecz w kilku dziedzinach
    # 25.10.2026 (wlasciciel: „artykul ma miec tyle, zeby byl ciekawy; jak bedzie o czyms
    # ciekawym, moze miec w huj dlugi, ale ma sie nie rozpisywac o pierdolach"): bogaty temat
    # NIE MA sztucznego sufitu — `max` to tylko zabezpieczenie kosztu (limit tokenow pisarza),
    # a `cel` i `min` mowia pisarzowi, jak duzo zwykle jest materialu. Sufit 1250 wyciety
    # w sierpniu (model kotwiczyl sie przy gornej granicy) dzialal jak skracanie.
    "RICH":   {"cel": 1400, "min": 900, "max": 4000},
    # jeden mechanizm, dobrze udokumentowany
    "SINGLE": {"cel": 650,  "min": 480, "max": 820},
    # USTALENIE NA JEDNO ZDANIE. Prompt odsiewu mowi o THIN wprost: „no article
    # at any length, it belongs in a note". Mimo to wpis tu jest, bo potok nie
    # ma prawa odmowic — artykul powstaje ZAWSZE (decyzja wlasciciela). Gdy
    # THIN jest jedynym, co przeszlo, ma dostac forme najkrotsza z mozliwych.
    #
    # Bez tego wpisu THIN wpadal w galaz domyslna, czyli RICH, i temat
    # o najmniejszej ilosci materialu dostawal 1075 slow do wypelnienia.
    # To jest DOKLADNIE ta usterka, przed ktora cala ta tabela powstala:
    # artykul o symbolu otwartego sloiczka mial material na trzysta slow
    # i wypelnil tysiac tym samym mechanizmem opisanym trzy razy.
    "THIN":   {"cel": 420,  "min": 300, "max": 560},
}


KOTWICE_DLUGOSCI = {
    # ZDANIE, KTORE PISARZ DOSTAJE TUZ PO CELU DLUGOSCI. Bylo jedno, wspolne
    # dla wszystkich poziomow: „the two articles this publication has approved
    # run 1048 and 1101 words, and neither felt short". Przy celu 420 slow
    # mowilo wiec pisarzowi, ze teksty przyjete przez to konto sa dwuipolkrotnie
    # dluzsze od tego, co ma napisac — czyli pracowalo PRZECIW jedynemu
    # mechanizmowi skalowania dlugosci, jaki tu zbudowano.
    "RICH": ("the two articles this publication has approved ran just over a thousand "
             "words because that is all they had to say; a story with more to say runs "
             "longer"),
    "SINGLE": ("this subject carries one mechanism, well documented. Our longer "
               "pieces run past a thousand words because they carry two. Shorter "
               "here is the right size, not a shortfall"),
    "THIN": ("this is the shortest form we publish, and it is the honest one for "
             "a finding this size. A longer text would be the same finding said "
             "again"),
}


def kotwica_dlugosci(glebokosc: str) -> str:
    """Zdanie kalibrujace dlugosc, dobrane do ilosci materialu."""
    return KOTWICE_DLUGOSCI.get((glebokosc or "").upper(), KOTWICE_DLUGOSCI["SINGLE"])


def dlugosc_dla(glebokosc: str) -> dict[str, int]:
    """Ile slow ma miec artykul o tej glebokosci.

    Galaz domyslna to SINGLE, nie RICH. Nieznana glebokosc znaczy „nie wiem,
    ile tu jest materialu" — a na to uczciwa odpowiedzia jest forma srednia,
    nie najdluzsza. Domyslny RICH kazal pisarzowi zapelnic tysiac slow zawsze,
    gdy model oddal cokolwiek spoza slownika.
    """
    return DLUGOSC_WG_GLEBOKOSCI.get(
        (glebokosc or "").upper(), DLUGOSC_WG_GLEBOKOSCI["SINGLE"])


TARGET_WORDS = 1400
MIN_WORDS = 900
MAX_WORDS = 4000

# Ile razy w jednym tekscie wolno powiedziec „moim zdaniem" i pochodne.
# Znakowanie wnioskowania jest DOBRE — recenzent wprost go chce, bo dzieki
# niemu smiala interpretacja nie liczy sie jako fakt bez pokrycia. Ale szesc
# takich zwrotow w jednym tekscie (artykul 0025) to juz tik, nie uczciwosc.
#
# UWAGA NA PULAPKE: sciecie tego licznika NIE MOZE oznaczac, ze pisarz zacznie
# podawac wnioski jako fakty, bo wtedy zamiast tiku dostaniemy zdania bez
# pokrycia — czyli wade powazniejsza. `pisarz.md` mowi wprost, ze wnioskowanie
# znaczy sie STRUKTURA zdania („zapis mowi X; czym to jest, to juz inna
# sprawa"), a nie doklejona formulka.
BUDZET_ZASTRZEZEN = 1

# Od ilu ZNANYCH ISTNIEJACYCH TEKSTOW temat uznajemy za nasycony.
#
# Skaut wymienia, co jego zdaniem juz o danym temacie napisano — i uzywamy jego
# pamieci PRZECIW niemu. „Wszyscy wierza X o zwyklym przedmiocie, a X jest
# nieprawda" to nie jest rzadki wglad, tylko GATUNEK z kanonem, ktory model ma
# wyuczony: zraszacze, chusteczki flushable, karta hotelowa przy telefonie,
# mydlo antybakteryjne, data na lekach, maszyna z pluszakami, wodoodpornosc
# telefonu. Model podaje je pierwsze, bo sa najczesciej opisane, czyli
# najlatwiej dostepne — a DOSTEPNOSC JEST ODWROTNOSCIA sygnalu, ktorego
# szukamy.
#
# Prog dwa, nie jeden: jeden przypomniany tekst zdarza sie przy kazdym temacie,
# ktory w ogole istnieje. Dwa znaczy, ze czytelnik juz to czytal.
NASYCENIE_OD_ILU = 2

# ILE UDOKUMENTOWANYCH AWARII ROBI Z TEMATU ARTYKUL.
#
# To jest kryterium, ktorego nie mielismy w ogole, i to przez jego brak
# wychodzily tematy wielkosci notki. Sama procedura to notka: „gdy maszyna do
# glosowania padnie, komisja wydaje karty tymczasowe" jest kompletna odpowiedzia
# w jednym zdaniu, a rozbicie jej na podpunkty daje rozdmuchana notke.
#
# Artykul niesie procedura, ktora POWSTALA, BO COS POSZLO NIE TAK — i to
# wielokrotnie. Regula zamykania konklawe wziela sie z trzyletniego wakatu
# zakonczonego dopiero wtedy, gdy mieszkancy zdjeli dach i obcieli kardynalom
# jedzenie. Bezpieczniki wstrzymujace notowania istnieja z powodu jednego dnia
# 1987 roku. Lancuch sukcesji glowy panstwa ma za soba zamach z 1963 i poprawke
# z 1967. Taki regulamin czyta sie jak blizny, a kazda blizna to scena z ludzmi.
#
# Dwa, nie jeden: jedna awaria to anegdota, dwie to juz wzorzec, ktory da sie
# pokazac.
PRECEDENSOW_NA_ARTYKUL = 2

# Co ile dni ma powstawac kopia listy subskrybentow, zanim alarm zacznie o niej
# przypominac. Eksportu NIE DA SIE zautomatyzowac — endpoint nie istnieje,
# a sondowanie nieudokumentowanych adresow to scraping wedlug regulaminu
# Substacka. Skoro krok jest reczny, ktos musi o nim przypominac, inaczej nie
# zdarzy sie nigdy. I nie zdarzyl sie: katalog `kopie/` nie istnial na produkcji
# ani jednego dnia, mimo ze skrypt do tego byl napisany.
KOPIA_SUBSKRYBENTOW_CO_ILE_DNI = 14

# KOGO WIAZE WYNIK. Drugie brakujace kryterium i drugi powod, dla ktorego
# tematy wychodzily mialkie. Zepsuta maszyna do glosowania to piecset glosow
# w jednym lokalu; zastrzelony prezydent zatrzymuje caly kraj w tej samej
# sekundzie. Oba maja spisana procedure, oba da sie sobie wyobrazic — rozni je
# wylacznie zasieg skutku.
#
# Na artykul potrzeba OBU rzeczy naraz: historii awarii i zasiegu. Sama
# historia bez stawki to ciekawostka, sama stawka bez historii to procedura.
ZASIEGI_ARTYKULOWE = ("AN_INDUSTRY", "A_COUNTRY")

# Ile ostatnich artykulow porownuje bramka ODCISK_FORMY.
ILE_TEKSTOW_DO_POROWNANIA_FORMY = 4

# Ile slow moze przypadac na jedno NOWE twierdzenie. Beat to zdanie, po ktorym
# czytelnik wierzy w cos innego niz zdanie wczesniej; powtorzenie tej samej
# tezy z nowym dowodem beatem NIE JEST.
#
# Artykul 0025 mial szesc beatow na 1097 slow, czyli jeden co 183 — i cztery
# pierwsze akapity byly jednym beatem rozpisanym na cztery. To jest wlasciwa
# miara rozdmuchania, znacznie lepsza niz sama liczba slow: mierzy wade
# bezposrednio, zamiast zgadywac ja z dlugosci.
SLOW_NA_BEAT = 150

# Artykuł powstaje po angielsku — konto jest anglojęzyczne.
ARTICLE_LANGUAGE = "English"

# =============================================================================
# SUFITY TOKENÓW — wyliczane z kontraktów powyżej
# =============================================================================

# Zachowawczo, żeby sufit był raczej za duży niż za mały. Zmierzone na starym
# agencie: CJK 2,19x, cyrylica 1,41x; dla angielskiego 3,5 znaku na token
# z zapasem.
CHARS_PER_TOKEN = 3.5

# Ile tokenów zajmuje rusztowanie JSON-a, klucze i pola opisowe poza samą treścią.
JSON_OVERHEAD_TOKENS = 1200


# Myślenie na Opusie 5 jest domyślnie włączone, liczy się jak tokeny wyjściowe
# i NIE jest częścią kontraktu — więc sufit wyliczony z samego kontraktu potrafi
# uciąć odpowiedź w połowie mimo poprawnej arytmetyki.
# 16 tys., bo modele DeepSeek v4 rozumują znacznie obficiej niż Claude i przy
# 6 tys. ucinało syntezę. Sufit nic nie kosztuje, dopóki nie zostanie zużyty —
# płacimy za tokeny, nie za limit.
# 28 tys., nie 16. Zmierzone na realnych przebiegach: DeepSeek-pro rozumuje
# 16-19 tys. tokenow przy zadaniach WIELOELEMENTOWYCH (szesc tematow, szesc
# ocen, szesc celow) niezaleznie od objetosci samej tresci. Przy zapasie
# rownym 16 tys. margines wynosil 1,15-1,21x, czyli zaden — i trzy etapy
# stalyby sie bomba z opoznionym zaplonem. Odsiew ucialo dwa razy pod rzad.
# Sufit nic nie kosztuje, dopoki nie zostanie zuzyty: placimy za tokeny,
# nie za limit.
THINKING_HEADROOM_TOKENS = 28000

# Głębokość myślenia. Jawnie, bo domyślne `high` na Opusie 5 potrafi podwoić
# rachunek za wyjście bez pytania.
#
# TO JEST POKRETLO WYLACZNIE DLA MODELI CLAUDE i tak ma zostac. Sprawdzone na
# trzydziestu dniach produkcji: z szesciu wpisow ponizej dociera do API DOKLADNIE
# JEDEN — `write`, bo tylko on chodzi na Claude. `scout`, `discovery`,
# `synthesis` i `review` chodza na DeepSeeku, a `forma` nie wywolala sie ani
# razu (dodana po ostatnim artykule).
#
# DeepSeek: DEEPSEEK_EFFORT dotyczy starego /responses, a aktualne
# transporty korzystaja z DEEPSEEK_EFFORT_FOR i DEEPSEEK_MYSLENIE.
#
# Wpisy dla etapow deepseekowych ZOSTAJA, bo wyrazaja intencje na wypadek
# przepiecia etapu na Claude. Zeby jednak nie byly cicha ozdoba, `llm.call`
# mowi RAZ NA PROCES, ktory wpis nie zadzialal i dlaczego.
EFFORT = {
    # NOTKI: `medium`, WPISANE SWIADOMIE — bo brak wpisu tez byl decyzja,
    # tylko nikt jej nie podjal.
    #
    # Do 5 wrzesnia 2026 `note` nie bylo na tej liscie, wiec `llm.call` nie
    # wysylal `output_config` wcale i Opus 5 pracowal na domyslnym ustawieniu
    # API. Zmierzone z rachunkow 4 wrzesnia: 2177 tokenow wyjscia na notke,
    # z czego sama notka to okolo 300. Reszta to rozumowanie, rozliczane jak
    # wyjscie — a wyjscie kosztuje 25 USD/mln wobec 5 USD/mln za wejscie.
    # To bylo 0,0544 z 0,0915 USD za notke, czyli 59% jej ceny, za myslenie
    # nad tekstem na 150 slow.
    #
    # `naprawa` dostaje to samo, bo to ta sama robota: poprawka notki wraca do
    # modelu, ktory ja napisal. Rozne pokretla dla pisania i poprawiania tego
    # samego tekstu znaczylyby, ze druga wersja mysli inaczej niz pierwsza.
    "note": "medium",
    "naprawa": "medium",
    # E13 — jedno zdanie do 40 slow: niski wysilek, bo rozumowanie liczy sie
    # jak wyjscie (25 USD/mln), a Flash pisze to zdanie bez rozumowania.
    "restack_opus": "low",
    # Przeslania sledztwa: WPISANE to, co i tak dzialalo. Bez wpisu nie szlo
    # zadne `effort`, a domyslny poziom Opusa 5.5 to `medium` (dokumentacja
    # Claude API) — tak przeszlo A/B z 27.09, wiec zachowanie sie nie zmienia.
    "przeslania": "medium",
    "pytania_ciekawosci": "medium",
    # SLEDZTWO — FALA 1 (25.10.2026, kontrakt): starszy redaktor jak plan,
    "krytyk_sledztwa": "medium",
    "spojnosc_potwierdz": "medium",
    # PONIZEJ: piec wpisow, ktore NIC NIE ROBIA — wszystkie te etapy chodza na
    # DeepSeeku, ktory tego pokretla nie czyta. Zostaja jako zapis intencji na
    # wypadek przepiecia etapu na Claude, i `llm.call` mowi raz na proces,
    # ktory wpis nie zadzialal. Ale to one sprawialy, ze lista wygladala na
    # zadbana — i dlatego przez tydzien nikt nie zauwazyl, ze jedynego drogiego
    # etapu na Claude na niej nie ma.
    "scout": "medium",
    "discovery": "medium",
    "synthesis": "high",
    "write": "high",
    "review": "high",
    "forma": "high",
}


def _tokens_for(chars: int) -> int:
    return int(chars / CHARS_PER_TOKEN) + JSON_OVERHEAD_TOKENS


MAX_TOKENS = {
    # 6 tematow: tytul, pytanie, ZLAMANE PRZEKONANIE, skad sie bierze, oceny
    "scout": _tokens_for(TOPIC_COUNT * 1400),
    # Jedna ocena na temat, kazda z uzasadnieniem. PODNIESIONE z 500 na 1100
    # znakow po realnym przebiegu: odkad temat niesie `broken_belief`
    # i `why_they_believe_it`, odsiew ma wiecej do przeczytania i wiecej do
    # powiedzenia, i ucielo mu odpowiedz w polowie JSON-a. Sufit nic nie
    # kosztuje, dopoki nie zostanie zuzyty — placimy za tokeny, nie za limit.
    "feasibility": _tokens_for(TOPIC_COUNT * 1100),
    # Dyskoveria dostaje budżet z zapasem, bo DeepSeek liczy do niego tokeny
    # rozumowania KAŻDEJ rundy wyszukiwania. Przy ciasnym budżecie kończył
    # szukanie i nigdy nie tworzył bloku `message`: 26 wyszukiwań, status
    # "completed", zero tekstu.
    "discovery": 32000,
    # Bibliotekarz oddaje grupy, nie eseje: mechanizm, czlonkowie,
    # czego brakuje. Sufit z zapasem, bo DeepSeek rozumuje obficie.
    "bibliotekarz": 12000,
    # Cztery obserwacje z cytatami plus dwa zdania. Nie esej.
    "warto_pisac": 6000,
    # Jedno zdanie do 40 slow plus uzasadnienie decyzji. Malo tekstu,
    # ale DeepSeek i tak rozumuje obficie — zapas zalatwia THINKING_HEADROOM.
    "restack": 3000,
    # E13 — to samo zdanie Opusem; zapas na jego rozumowanie przy `low`.
    "restack_opus": 4000,
    # Kilku kandydatow po cztery krotkie pola. Nie esej.
    "fedreg": 8000,
    # DOKŁADNIE tyle, ile prosi prompt: 12 fragmentów po 700 znaków plus liczby
    "classify": _tokens_for(
        CLASSIFY_MAX_EXCERPTS * CLASSIFY_MAX_EXCERPT_CHARS + 2000
    ),
    # Odpowiedz to jedna liczba i jedno zdanie uzasadnienia.
    "powtorka": _tokens_for(400),
    # Siedem pol, w tym do pieciu par pytanie-odpowiedz. Nie esej, ale tez
    # nie jedno zdanie — to material do pisania, nie werdykt.
    "rozbior": _tokens_for(2600),
    # Parowanie oddaje same identyfikatory i jedno zdanie uzasadnienia na
    # grupe — krotko, ale przy dwudziestu faktach grup moze byc kilka.
    "parowanie": 8000,
    # karta: twierdzenia z cytatami, liczby, sprzeczności, granice.
    # SUFIT Z WIEKSZEGO TRYBU (25.10.2026): ten sam etap pisze karte artykulu (8)
    # i karte sledztwa (16 twierdzen, glosy, pola `q`/`kind`/`slot`). Sufit
    # policzony z osmiu ucialby karte sledztwa w polowie JSON-a, a nieuzyty
    # zapas nic nie kosztuje.
    "synthesis": _tokens_for(
        max(CARD_MAX_CONFIRMED, CARD_MAX_CONFIRMED_SLEDZTWO)
        * (CARD_MAX_CLAIM_CHARS + CLASSIFY_MAX_EXCERPT_CHARS + 120)
        + CARD_MAX_NUMBERS * 200
        + CARD_MAX_GLOSOW * 450
        + 4000
    ),
    # artykuł plus zapas na myślenie
    "write": _tokens_for(MAX_WORDS * 7) + 6000,
    # Recenzja rozlicza KAŻDE zdanie i jest najdroższa w tokenach wyjścia:
    # DeepSeek dawał tu 19-22 tys. tokenów, a przy 28 764 ucięło go na żywo
    # i straciliśmy główny sygnał jakości. Sufit nic nie kosztuje, dopóki nie
    # zostanie zużyty.
    "review": 48000,
    "forma": 24000,
    "note": _tokens_for(400) + 8000,
    "note_tani": _tokens_for(400) + 8000,   # ten sam kontrakt, inny pisarz
    "note_mimo": _tokens_for(400) + 8000,   # ten sam kontrakt, Xiaomi MiMo (E11)
    "notka_przeslania": _tokens_for(400) + 8000,   # ten sam kontrakt, Flash z myslenie
    "notka_przeslania_fakt": _tokens_for(400) + 8000,   # j.w.
    "comment": _tokens_for(600) + 8000,
    "reply": _tokens_for(600) + 8000,
    "bank": 24000,
    "factcheck": 24000,
    # Naprawa oddaje caly tekst od nowa plus jedna linie uzasadnienia — czyli
    # tyle samo co oryginal. Sufit jak przy `note`/`comment`, bo to jest to
    # samo zadanie pisarskie, tylko z narzuconym materialem.
    "naprawa": _tokens_for(400) + 8000,
    "naprawa_komentarza": _tokens_for(600) + 8000,
    # Pytanie o stan modeli wraca lista kilkunastu pozycji z datami —
    # krotka odpowiedz, ale wyszukiwanie dokłada do wyjscia swoje rundy.
    "aktualne_modele": 16000,
    # Proby nowych modeli: jedno zdanie JSON-u albo jedno wyszukiwanie.
    # Wpis jest potrzebny `_preflight`, ktory pilnuje budzetu takze tych prob.
    "nowe_modele": 1500,
    "curiosity": 24000,
    # Radar: do pietnastu grup po kilka identyfikatorow i dwa zdania.
    "radar": 6000,
    # Karta glebi: do pieciu liczb z cytatem, dwa cytaty, pytanie.
    "glebia": 4000,
    # Sledztwo: werdykt nowosci (jedno zdanie + numery) i trzy przeslania po
    # kilka zdan. Rozumowanie wlaczone, stad zapas.
    "nowosc": 12000,
    # PRZESLANIA PRZELICZONE NA SZESC KATOW I SEDNO (25.10.2026, spec §9 pkt 12):
    # kat ma kilkanascie pol (wniosek, ai_link, why_care, naglowek, hak, fakty,
    # zalozenie, sprawdzian...), ok. 2,5 tys. znakow JSON-u, czyli ok. 700
    # tokenow; szesc katow, sedno i lista ustalen to ok. 6 tys. tokenow tresci.
    # 12 tys. to dwukrotny zapas na samej tresci, a rozumowanie ma osobno
    # `THINKING_HEADROOM_TOKENS` doliczane nizej.
    "przeslania": 12000,
    "przeslania_zapas": 12000,
    "seria_lekka": 8000,
    "seria_lekka_zapas": 8000,
    "seria_redakcja": 6000,
    "dokumenty_lekkie": 3000,
    "rozkmina_wybor": 6000,
    "zaklady_wyciag": 6000,
    "zaklady_sprawdzenie": 8000,
    "zaklady_notka": 4000,
    "promocja_repo": 5000,
    "teza_artykulu": 6000,
    "kategoria_historii": 3000,
    "wielkie_historie": 4000,
    "pytania_ciekawosci": 8000,
    # SLEDZTWO — FALA 1 (25.10.2026, kontrakt). Plan przy odmowie Sonneta — ten
    # sam kontrakt co plan; starszy redaktor oddaje najwyzej trzy pozycje.
    "pytania_ciekawosci_zapas": 8000,
    "krytyk_sledztwa": 4000,
    "krytyk_sledztwa_zapas": 4000,
    # Spojnosc: do trzech znalezisk po dwa cytaty i zdanie uzasadnienia (ok. 600 tokenow tresci),
    # a rozumowanie ma osobno `THINKING_HEADROOM_TOKENS` doliczane nizej.
    "spojnosc": 4000,
    "spojnosc_potwierdz": 3000,
    "spojnosc_potwierdz_zapas": 3000,
    "persona_spojnosc": 3000,
    "persona_natura": 300,
    # Do szesciu zdan, kazde jedno zdanie odpowiedzi.
    "naprawa_artykulu": 6000,
    # Trzy wnioski po kilka krotkich pol.
    "wniosek": 6000,
    "grafika": 4000,
    "cele": 6000,
    "wybor": 6000,
}

# --- notki i komentarze ------------------------------------------------------
# SUFIT PODNIESIONY 4 wrzesnia 2026 DECYZJA WLASCICIELA: „chce zeby notki mialy
# sens, te ktore teraz dajemy nie maja sensu". Stalo tu 64 i to okno pochodzilo
# z CUDZYCH analiz zaangazowania Substacka (33-64 slowa = 449 srednich reakcji,
# 65-256 wyraznie mniej).
#
# DLACZEGO USTEPUJE. Tamten pomiar jest o zaangazowaniu, nie o zrozumialosci,
# a na NASZYCH danych zaangazowanie nie odroznia notki dobrej od belkotu —
# zmierzone 3 wrzesnia na 34 notkach od przestawienia konta: otwarcie konkretne
# 3,2 reakcji, abstrakcyjne 3,0, bez ani jednej liczby 3,1. Plasko. Trzymalismy
# wiec prog, ktory u nas niczego nie mierzy, i wyrzucalismy przez niego gotowe
# notki: 4 wrzesnia w porownaniu promptow najlepsza z osmiu wersji przepadla,
# bo miala 65 slow zamiast 64.
#
# 120 nie jest nowym celem, tylko miejscem, w ktorym notka przestaje byc notka.
# Prompt mowi wprost: krotka notka nie jest lepsza, jest tylko krotsza — pisz
# tyle, ile potrzebuje mysl, i ani slowa wiecej.
#
# 25.10.2026 — 40-65 SLOW JAKO ZASADA (decyzja wlasciciela po porownaniu calej
# historii obu kont). Mediana dlugosci notek NIE rosla 62 -> 96 -> 109 -> 113 slow,
# a mediana wyswietlen na notke spadala 22 -> 13 -> 10 -> 9; drugie konto pisze
# krotsze notki i jego zasieg sie nie zawalil (liczby w rejestrze lokalnym).
# Najlepsze notki NIE w historii mialy
# 52-64 slowa. Sens z 4.09 („notki maja miec sens") zostaje: notka niesie jedna
# mysl, a glebie daja seria katow sledztwa (`sledztwo.RODZAJE`) i artykul.
# Zakonczylo to E17 (polowa notek krotka) przed terminem.
# 25.10.2026, wieczorem: wlasciciel — „notki nie maja miec sztywnych ograniczen, widelki
# owszem, ale ma konczyc mysl, zeby to mialo sens; to jest pisanie, a nie matematyka".
# Okno 40-85 to WSKAZOWKA dla pisarza i pomiar (`length_ok`); nigdzie nie odrzuca ani nie tnie.
# 13.11.2026 — 40-70 I POLECENIE KROTKIEJ NOTKI DLA WSZYSTKICH (wlasciciel: „ok to zrob te zmiany",
# po porownaniu obu kont). Okno 40-85 z poleceniem „take them if the point needs more" dawalo
# w praktyce 80-180 slow (26.10-12.11: mediana zwyklych notek 103), mediana wyswietlen 10; NIA pisze
# ok. 57 slow i ma 23-26. Wewnatrz NIE notki 71-90 slow x1,31 [1,09-1,54] wobec >110 (`co_dziala`),
# ramie „on" E22 x1,34. Nadal NIC NIE TNIEMY: to polecenie i pomiar, nie bramka.
NOTE_MIN_WORDS = 40
NOTE_MAX_WORDS = 70
# 13.11.2026: notka dluzsza niz to wraca do pisarza po krotsza wersje (`stages.skroc_notke`); proba na sucho: 84-159 slow przy oknie 40-70.
NOTE_SKROC_POWYZEJ = 75

# DLUGA NOTKA — OKNO OSOBNE, BO SUFIT 64 SLOW MA ZMIERZONY KOSZT.
#
# Sufit wyzej optymalizuje ZAANGAZOWANIE i ma zrodlo. Nie optymalizuje
# ZROZUMIALOSCI i to sie 3 wrzesnia 2026 zemscilo: wlasciciel przeczytal
# opublikowana notke trzy razy i nie wiedzial, o czym jest.
#
# ZMIERZONE tego dnia na wszystkich 34 notkach od przestawienia konta:
#   * reakcje NIE odrozniaja notki zrozumialej od belkotu — otwarcie
#     konkretne 3,2, abstrakcyjne 3,0, bez liczb 3,1. Plasko.
#   * czyli sygnal, pod ktory ustawiony jest sufit, u nas nie istnieje.
#
# Wlasciciel przepisal te sama notke recznie: 158 slow. Rozklad tych slow:
# 28 na definicje terminu zwyklymi slowami, 65 na przylozenie jej do
# czytelnika, 24 na to, jak wyglada wersja porzadna, 35 na zalecenie.
# W 64 slowa miesci sie DOKLADNIE JEDEN z tych czterech blokow — wiec model
# zostawia teze, a wycina definicje i rozpisanie. Aforyzm nie jest stylem,
# ktory wybralismy; jest osadem po scisnieciu 158 slow do 64.
#
# DLATEGO EKSPERYMENT, A NIE PODNIESIENIE SUFITU. Jedna forma
# (`WYJASNIENIE`) dostaje wlasne okno; reszta zostaje na 33-64. Przy dziesieciu
# notkach na dobe i dziewieciu formach w rotacji wypada okolo jednej dziennie.
# Rozstrzygnie to `nad_wzorcem_24h` — notka wobec wlasnej sredniej konta —
# a nie kolejna dyskusja o tym, czy dluzsze jest lepsze.
NOTE_MIN_WORDS_DLUGA = 120
NOTE_MAX_WORDS_DLUGA = 200          # sufit ustawiony przez wlasciciela

# Formy pisane w dlugim oknie. Zbior, nie pojedyncza nazwa, zeby dolozenie
# drugiej dlugiej formy nie wymagalo dotykania `zakres_slow`.
# PUSTY OD 25.10.2026 — wszystkie notki w oknie 40-65 (patrz `NOTE_MAX_WORDS`);
# WYJASNIENIE zostaje w rotacji jako krotkie wyjasnienie krok po kroku.
FORMY_DLUGIE: set[str] = set()


def zakres_slow(forma: str | None) -> tuple[int, int]:
    """Ile slow wolno tej formie. JEDNO ZRODLO dla promptu, pomiaru i naprawy.

    Trzy miejsca w `stages` czytaly `NOTE_MIN_WORDS`/`NOTE_MAX_WORDS` osobno:
    prompt dostaje zakres, `length_ok` mierzy gotowy tekst, a naprawa dostaje
    wlasne `min_slow`/`max_slow`. Rozjazd miedzy nimi znaczy, ze model dostaje
    jedno polecenie, a kod mierzy wedlug innego — i notka odpada za posluszenstwo.
    """
    if forma in FORMY_DLUGIE:
        return NOTE_MIN_WORDS_DLUGA, NOTE_MAX_WORDS_DLUGA
    return NOTE_MIN_WORDS, NOTE_MAX_WORDS

# Ilu kandydatow generujemy. Dawniej bylo pieciu, potem trzech; dodatkowe
# warianty tego samego zdania niczego nie dokladaly, a placilismy za nie i ich
# weryfikacje. Dzis notke pisze Opus, a kandydat jest jeden.
# JEDEN WARIANT, NIE TRZY. Trzy istnialy tylko po to, zeby po napisaniu wybrac
# ten, ktory nie powtarza pierwszego slowa poprzednich notek — czyli placilismy
# za dwa wyrzucone teksty, zeby zalatwic cos, o czym wystarczylo modelowi
# POWIEDZIEC. Od kiedy dostaje liste ostatnich otwarc w prompcie, konkurencja
# jest zbedna.
#
# To jest najwieksza pojedyncza oszczednosc w calym systemie: przy pieciu
# notkach dziennie roznica wynosi 28 dolarow miesiecznie — wiecej niz kosztuje
# cala reszta agenta razem wzieta.
#
# Zostawiamy pokretlo: gdyby jakosc spadla, wystarczy wrocic do 2 albo 3.
# TOR SLEDZTWA (25.10.2026): „lekkie" = fakty z kilku zrodel + jedna seria napisana jednym wywolaniem
# tanim modelem (`artykul_z_puli._badanie_lekkie`); „gleboko" = plan soczewek, ksiega pytan, krytyk
# (`_badanie_sledztwa`). Flaga `--gleboko` wybiera gleboki tor na jeden przebieg.
SLEDZTWO_TRYB = "lekkie"


# ROZKMINA (26.10.2026): przekrojowa seria o oknie dat z roznych historii. Co ile dni najwyzej i przy jakiej
# kolejce wolno ja zaczac (kolejka notek nie moze sie rozlewac: rozkmina dokleja 3-5 wpisow).
# 16.11.2026: 3 -> 4 (analiza przyrostu: ok. 48% kosztu idzie na wlasne notki, ktore daly 3 z 21 przypisanych
# zapisow; zapisy przychodza z restackow i komentarzy). Nadal co najmniej jedna rozkmina na tydzien artykulu.
ROZKMINA_CO_DNI = 4
ROZKMINA_MAX_KOLEJKA = 8


# KSIEGA ZAKLADOW (27.10.2026, `zaklady.py`): publiczne zgadywania z notek sa liczone i rozliczane. Wylacznik
# zatrzymuje caly obieg (wyciag, sprawdzenia i notki rozliczajace); statystyki ksiegi dalej sie licza.
ZAKLADY_WLACZONE = True
# Ile zakladow najwyzej z jednej grupy notek i jak daleko mozna ustawic termin (dni od dzis); stoja w configu,
# bo wchodza do promptu wyciagu jako NASZE wartosci (kotwica zaufania).
ZAKLADY_MAKS_Z_SERII = 2
ZAKLADY_MAKS_DNI_DO_TERMINU = 400


# ARTYKUL TYGODNIA Z LEKKIEGO SLEDZTWA I ROZKMINY (27.10.2026, wlasciciel: „artykul z najlepszej rozkminy, z co
# najmniej dwoma niezaleznymi zrodlami pod teza naglowka”). Do tej pory artykul ze sledztwa pisal tylko ciezki tor
# (poziom L/XL, ksiega pytan, rekordy pierwotne), a lekki tor, ktory chodzi codziennie, nie mial jak go uniesc, wiec
# tydzien szedl artykulem z puli. `ARTYKUL_Z_LEKKIEGO = False` wraca do starego zachowania.
ARTYKUL_Z_LEKKIEGO = True


def dzisiaj():
    """Dzisiejsza data UTC (ISO) do promptow — NASZA wartosc (kotwica zaufania)."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).date().isoformat()


def opis_typu_historii(typ):
    """Rodzaj historii w prompcie serii lekkiej — NASZA stala (kotwica zaufania), nie tresc zrodel."""
    if typ == "rozkmina":
        return "Today we are thinking, not reporting: this piece connects several stories and says what we make of them"
    return "a new AI model or product" if typ == "premiera" else "an AI news story"


# Wskazowka dlugosci notki serii w promptach (E22, `EKSPERYMENTY["dlugosc_serii"]`). NASZA stala: do promptu idzie
# przez `dlugosc_serii(ramie)`, nigdy tresc ze zrodel.
DLUGOSC_SERII = {"on": "usually 30–60 words", "off": "usually 50–110 words"}


def dlugosc_serii(ramie):
    """Wskazowka dlugosci dla ramienia E22; nieznane albo puste ramie = krotka (on, zasada od 13.11.2026)."""
    return DLUGOSC_SERII.get(str(ramie or ""), DLUGOSC_SERII["on"])


def liczba_notek_serii(n):
    """Ile notek najwyzej prosi seria lekka: 2-6, zawsze nasza liczba (kotwica zaufania)."""
    try:
        return max(2, min(6, int(n)))
    except (TypeError, ValueError):
        return 5

NOTE_CANDIDATES = 1
# Ile ciekawostek szukamy naraz. Cztery z pięciu notek dziennie stoją na nich,
# a jedno szukanie kosztuje tyle co jedno — więc bierzemy zapas na kilka dni.
# DZIEDZINY, Z KTORYCH BIORA SIE TEMATY NOTEK.
#
# Historia tej listy w dwoch krokach.
#
# KROK PIERWSZY: prompt mial na sztywno piec obszarow — lotniska, supermarkety,
# subskrypcje, miasta, codzienna technika. Lista zuzytych faktow blokowala
# powtorzenie konkretu, ale nie blokowala krazenia po tym samym terytorium, i
# widac to w dwunastu pierwszych notkach: jajka, mleko, bankomat, banknoty,
# winda, znak stop, dlugopis, hydrant. Amerykanska infrastruktura i przepisy
# konsumenckie w kolko. Komentarze rotowaly osiemnascie hasel od poczatku;
# notki nie rotowaly nic. Stad rotacja i druga os (GENERATORY).
#
# KROK DRUGI, 25 sierpnia 2026: cala lista wymieniona z codziennej
# infrastruktury na SZTUCZNA INTELIGENCJE — decyzja wlasciciela o tym, o czym
# konto ma pisac. Rotacja i generatory zostaja bez zmian, bo problem, ktory
# rozwiazywaly, jest ten sam: bez drugiej osi model wraca tam, gdzie mu
# najlatwiej.
#
# CALA DWUNASTKA GENERATOROW PRZETRWALA TE ZMIANE bez jednej poprawki i to
# jest celowe. Sa neutralne wobec tematu, a pod AI trafiaja wrecz lepiej niz pod
# szampon: MEASUREMENT („liczba, ktora wyglada na pomiar, a jest pasmem") to
# dokladnie benchmark, MIRROR („dwie jurysdykcje, przeciwne zasady") to AI Act
# obok Waszyngtonu, DECIDER („ktos to wybral, ma nazwisko i date") to czlowiek,
# ktory ustawil prog odmowy.
#
# TEGO SAMEGO DNIA, PO ZMIERZENIU PIERWSZEGO PRZEBIEGU, doszly do nich dwa
# nowe: SEEMING i UNBIDDEN. Powod stoi przy nich samych — dwanascie starych
# pyta o liczbe, jurysdykcje, decydenta i awarie, a zadne o zachowanie samego
# systemu, wiec zaden fakt z przebiegu nie stanal pod wielkim pytaniem.
DZIEDZINY_CIEKAWOSTEK = (
    # --- co te systemy realnie robia i jak sa zbudowane ---------------------
    "how a model is actually trained, and which step costs what",
    "what happens between your question and the answer appearing",
    "context windows, memory and what a system forgets on purpose",
    "tokenizers: why a machine sees text differently than you do",
    "fine-tuning, distillation and making a small model punch up",
    "retrieval: how a system looks something up before answering",
    "agents that use tools, and where the loop breaks",
    "multimodal systems: images, audio and video as one problem",
    "open-weight models and what 'open' turns out to mean",
    "inference cost: why the same answer has three different prices",

    # --- pomiar, czyli miejsce gdzie najczesciej sie klamie ------------------
    "benchmarks, leaderboards and what a score actually counts",
    "evaluation sets, contamination and testing on the answers",
    "what 'state of the art' means and who decides it is over",
    "human preference ratings and the people paid to give them",
    "reproducing a published result, and how often it fails",
    "the gap between a demo and the same system on a bad day",

    # --- sprzet, prad, pieniadze --------------------------------------------
    "chips: who makes them, who cannot buy them, and why",
    "data centres, cooling and where the electricity comes from",
    "the physical supply chain behind one training run",
    "what an AI company actually sells, and to whom",
    "compute deals, cloud credits and circular money",
    "the cost of a query versus the price on the invoice",

    # --- w swiecie: nauka, medycyna, praca -----------------------------------
    "AI in drug discovery, and which part is genuinely new",
    "protein structure, materials and problems that were stuck",
    "diagnosis, screening and where a model beats or loses to a doctor",
    "AI in weather, climate and physical simulation",
    "mathematics and proof: what a machine has and has not done",
    "robots: what is hard about a hand, a door, a staircase",
    "self-driving: the last few percent and why it costs everything",
    "AI in warfare, targeting and the decisions being delegated",
    "which jobs changed first, measured rather than predicted",
    "translation, subtitles and languages with almost no data",

    # --- ludzie, prawo, wladza -----------------------------------------------
    "the EU AI Act, and the same question answered in Washington",
    "copyright, training data and cases actually filed",
    "who owns the output, in law rather than in terms of service",
    "safety testing, red teams and what a system card omits",
    "model refusals, guardrails and how they are removed",
    "surveillance, face recognition and where it is already running",
    "deepfakes, provenance and proving a recording is real",
    "AI in schools, exams and detection tools that do not work",
    "chatbots as companions, therapists and what that does",
    "the people labelling data, where they are and what they are paid",

    # --- historia i to, co juz przerabialismy --------------------------------
    "an AI idea from decades ago that only now had the hardware",
    "a previous AI winter, and what its promises sounded like",
    "a technology hype cycle that resolved, and how it resolved",
    "the researchers who were right early and ignored",
)
ILE_DZIEDZIN_NA_PRZEBIEG = 5

# CO DRUGIE SZUKANIE BEZ ZACZYNU Z KANALOW — 7 wrzesnia 2026.
#
# CO ZMIERZYLEM. Wlasciciel: „na koncie zrobila sie monotonia, jak na tablicy
# ogloszen". Sprawdzilem najpierw, czy to styl — NIE JEST: na 60 notkach ery AI
# jest 60 roznych otwarc, zero powtorzonych, a rotacja form dziala. Monotonia
# siedzi w TEMACIE. Bank, 131 wolnych faktow:
#
#     tylko branza (ceny, modele, benchmarki, firmy)     92  (70%)
#     o swiecie (ludzie, szkola, sad, praca, zdrowie)     8  (6%)
#     jedno i drugie                                     27
#
# A LISTA DZIEDZIN JEST ZBALANSOWANA: z 46 pozycji 22 sa branzowe, 20 o swiecie,
# 4 historyczne. Losujemy piec, wiec powinno wychodzic pol na pol. Nie wychodzi,
# bo model dostaje w tym samym prompcie DRUGIE, MOCNIEJSZE zrodlo tematu:
#
#     zaczyn z kanalow   2201 znakow, konkretne datowane naglowki branzowe
#     dziedziny          315 znakow, abstrakcyjne opisy obszarow
#
# Siedem razy wiecej miejsca i konkret zamiast abstrakcji. Do tego `ciekawostki.md`
# mowilo wprost: „Work the grid, but work it ON THE WEEK'S SUBJECTS".
#
# DLACZEGO KODEM, A NIE PROSBA W PROMPCIE. Bo „prosba w prompcie nie jest
# bramka" — to jest w tym projekcie zapisane krwia. Poprawilem tez tamto
# zdanie i opis pola `domain`, ale gwarancje daje dopiero to: PRZY CO DRUGIM
# SZUKANIU ZACZYN W OGOLE NIE IDZIE DO MODELU. Wtedy siatka dziedzin nie ma
# z czym przegrac, bo nie ma konkurencji.
#
# Parzystosc liczona z DOBY, wiec jest deterministyczna i da sie ja odtworzyc
# z dziennika — tak samo jak przy wyborze pisarza.
#
# JAK COFNAC: `False`.
ZACZYN_CO_DRUGIE_SZUKANIE = True

CURIOSITY_BATCH = 8
# Ile ostatnio zuzytych faktow pokazujemy szukajacemu jako zakaz powtorki.
# Bez tego to samo szukanie codziennie oddaje te same slynne osiem.
CURIOSITY_MEMORY = 60

# Ile OSTATNICH WYSTAWIONYCH NOTEK bot pamieta, wybierajac material na dzis.
# `None` = WSZYSTKIE, jakie kiedykolwiek wyszly. To jest stan obowiazujacy.
#
# Rozne od `CURIOSITY_MEMORY`, ktore pamieta zuzyte FAKTY po dokladnym odcisku.
# Ten sam fakt powiedziany innymi slowami daje inny odcisk i przechodzil — tak
# poszly dwie notki o symbolu otwartego sloika, 23 i 24 sierpnia.
#
# BYLO 12, czyli okolo czterech dni. Wlasciciel chce zera powtorzen NIGDY, wiec
# okno znika. Bez tego powtorka sprzed pieciu dni przechodzila z automatu:
# ochrona konczyla sie nie o polnocy, tylko o dwunastej notce.
#
# Czy to kosztuje falszywe alarmy — ZMIERZONE 2026-08-25 na 29 wystawionych
# notkach (`stages.pamiec_wystawionych` niesie caly rachunek):
#     okno 8, 12, 20, 40 oraz PAMIEC PELNA  ->  5 blokad, te same piec.
# Zero roznicy. Wszystkie 5 to prawdziwe powtorki (3x jajka, 3x kod zywicy,
# 2x szampon), zero falszywych. Z 399 par o ROZNYCH tematach prog miedzy
# dniami nie przepuscil ani jednej.
#
# Ta stala zostaje jako JEDYNA dzwignia odwrotu: wpisanie tu liczby wraca do
# okna, bez ruszania kodu. Tak samo jak `FOLLOW_MIESIECZNIE` przy obserwacjach
# — wylaczenie ma byc jedna stala, a nie wypruciem bloku.
#
# TA DZWIGNIA ZDALA EGZAMIN W OBIE STRONY. Obserwacje byly wylaczone od
# 23 sierpnia do 1 wrzesnia 2026 i wlaczenie ich z powrotem kosztowalo jedna
# liczbe — blok czekal nietkniety. Ale dzwignia ma tez druga strone, ktora
# wtedy zawiodla: dopoki zero stalo w konfiguracji Z WYJASNIENIEM, nie bylo
# jak zauwazyc, ze wyjasnienie jest falszywe. Wylaczenie na jedna stala jest
# tanie w odwrocie i drogie w rewizji.
# OKNO WRACA 7 WRZESNIA 2026 — DZWIGNIA ODWROTU, O KTOREJ MOWI AKAPIT WYZEJ,
# ZOSTALA WLASNIE POCIAGNIETA. I to jest jej pierwsze uzycie.
#
# CO SIE ZMIENILO OD TAMTEGO POMIARU. Pamiec bez konca zmierzono 25 sierpnia
# na DWUDZIESTU DZIEWIECIU notkach: okna 8, 12, 20, 40 i pamiec pelna dawaly
# te same piec blokad, zero roznicy. Dzis notek jest DZIEWIECDZIESIAT i
# roznica jest cala.
#
# ZMIERZONE 7 wrzesnia na zywym banku (131 wolnych faktow, ile PRZECHODZI):
#
#     okno  8   ->  23 fakty (18%)
#     okno 12   ->  22       (17%)
#     okno 20   ->  22       (17%)
#     okno 30   ->  20       (15%)
#     okno 40   ->  19       (15%)
#     bez konca ->  14       (11%)
#
# I CO Z TEGO WYNIKALO NA KONCIE — zapora dusila produkcje coraz mocniej:
#
#     dzien   odrzuconych przez zapore   wyszlo notek
#     01.09            1                      1
#     03.09           14                      4
#     05.09           24                      8
#     06.09           31                      6
#     07.09            5                    ZERO
#
# 7 wrzesnia poranny przebieg wzial osiem kandydatow ze spizarni, WSZYSTKIE
# odpadly na wspolnej nazwie („face", „critical", „astra's", „openai's",
# „google"), a dobranie nowych odmowilo, bo bank jest pelny. Zakleszczenie:
# material jest, tylko caly zderza sie z tym, co juz napisalismy.
#
# PRZYCZYNA JEST W ARYTMETYCE, NIE W ZLEJ NAZWIE. Zapora zwalnia nazwe dopiero,
# gdy wystapi co najmniej cztery razy w NASZYCH notkach. Przy 90 notkach mamy
# 134 rozne nazwy, z czego 132 wystepuja rzadziej — wiec blokuja. „google"
# wystapil RAZ w calym korpusie i blokowal.
#
# DLACZEGO 20, A NIE MNIEJ. Okna 12 i 20 daja tyle samo (22 fakty), wiec biore
# WIEKSZE — mniejsze nie kupuje nic, a traci pamiec. Przy trzech notkach na
# dobe 20 notek to okolo TYGODNIA, czyli tyle, ile czytelnik realnie widzi,
# przewijajac profil.
#
# CZEGO TO NIE DOTYKA. Zapora „to samo, co juz DZIS wystawiamy" (`unikaj`) jest
# OSOBNA i obowiazuje bez zmian. Incydent, dla ktorego caly ten mechanizm
# powstal — trzy notki o GLM-5.3 jednego dnia, 31 sierpnia — lapie sie wlasnie
# w niej. Okno dotyczy wylacznie porownania MIEDZY DNIAMI.
#
# JAK COFNAC: wpisac tu z powrotem `None`.
PAMIEC_NOTEK = 20

# ILE DNI MOZE MIEC ZRODLO FAKTU, KTORY TWIERDZI COS O STANIE TERAZ.
#
# Wlasciciel ustawil to sam, dwa razy. Najpierw ogolnie: „cos, co mialo sens w
# styczniu 2026, w maju juz moze byc nieaktualne" — cztery miesiace. Potem, po
# zlapaniu notki o o1, konkretnie: dane maja byc „max 2-3 miesiace do tylu".
#
# Stad 90 dni, a nie 180, ktore wpisalem najpierw. To jest decyzja wlasciciela
# o tym, jak swieze ma byc konto, nie wynik pomiaru — i tak jest zapisana.
#
# Zlapane na zywym tekscie: notka o ukrytych tokenach w modelach o1, napisana
# 25 sierpnia 2026 na podstawie artykulu o ich premierze z konca 2024. Okolo
# 700 dni. Sprawdzanie faktow ja przepuscilo, bo fakt byl PRAWDZIWY.
# SKROCONE Z 90 NA 30 DNI — 3 wrzesnia 2026, po pomiarze na tym, co WYSZLO.
#
# 90 dni bylo decyzja wlasciciela i przez to jej nie kwestionowalem, choc rano
# tego samego dnia sam zauwazylem w banku fakty sprzed kwartalu. To bylo
# uleglosc, nie ostroznosc: wystarczylo policzyc, ile z nich naprawde poszlo
# na konto.
#
# ZMIERZONE na 38 faktach uzytych w calej historii, wiek zrodla W CHWILI
# WYSTAWIENIA notki:
#     <=7 dni  14      31-60   4
#     8-14      4      61-90   4
#     15-30     7      >90     5
# Czyli 13 z 38 notek (34 procent) stalo na fakcie starszym niz miesiac, a
# PIEC na starszym niz wlasna regula 90 dni — bo wiek sprawdzalo sie tylko
# przy wkladaniu do banku, nie przy wyjmowaniu (domkniete tego samego dnia).
#
# Konto pisze o AI. Fakt sprzed kwartalu nie jest w tej dziedzinie
# ciekawostka, tylko archiwum — a 91 procent naszego zasiegu idzie do ludzi,
# ktorzy nas nie znaja i oceniaja po jednej notce.
#
# CO TO KOSZTUJE: bank spada z 16 na 11 wolnych faktow. Dlatego razem z ta
# zmiana idzie poprawka limitu dobierania (stages._ile_prob_wolno_dzis): nieudane
# szukanie przestaje zjadac dzienny przydzial.
MAKS_WIEK_ZRODLA_DNI = 30

# Slowa, po ktorych poznajemy, ze zdanie twierdzi cos o STANIE SWIATA TERAZ,
# a nie opowiada o zdarzeniu z wlasna data. Tylko takie zdania podlegaja
# progowi wieku — wyrok sadu z 2023 roku jest dobry i bedzie dobry dalej.
TWIERDZI_O_TERAZ = (
    "now", "currently", "today", "these days", "at present",
    "newest", "latest", "the first", "the only", "the fastest", "the best",
    "state of the art", "state-of-the-art", "cutting edge", "leading",
    "costs", "cost is", "is priced", "price is", "charges", "sells for",
    "is available", "you can now", "offers", "supports", "recommends",
    "no longer", "has become", "is the standard", "generate", "generates",
)

# Slowa, ktore mowia, ze rzecz jest W TRAKCIE ZNIKANIA. Publikacja o AI nie ma
# po co opisywac czegos, co za osiem tygodni przestanie istniec — a dokladnie
# to sie stalo z o1.
ZNIKA = (
    "deprecat", "retired", "retirement", "sunset", "end of life",
    "end-of-life", "will be removed", "shutting down", "discontinued",
    "no longer available", "legacy model", "being phased out",
)

# NAZWA PRODUKTU Z NUMEREM WERSJI. Wlasciciel: „nie ma mi pisac o GPT 5.0, jak
# jest juz 5.5". Zdanie, ktore nazywa konkretna wersje, starzeje sie razem z
# nia — nawet gdy sam fakt pozostaje prawdziwy. Dlatego nazwanie wersji samo w
# sobie wlacza prog wieku.
#
# Wzorzec celuje w rodziny, ktore realnie numeruja wydania. Nie probuje byc
# pelna lista modeli swiata — taka lista przeterminowala by sie szybciej niz
# material, ktory ma pilnowac.
WZORZEC_WERSJI = (
    # LITERA PO CYFRZE. Wzorzec konczyl sie na `[0-9]+(\.[0-9]+)?\b`, wiec
    # "GPT-5" lapal, a "GPT-4o" NIE — po czworce idzie "o", czyli znak slowa,
    # i granica `\b` nie pasowala. Zmierzone przez audyt: dziura obejmowala
    # cala rodzine 4o, w tym "GPT-4o mini". Dodane `[a-z]?` zamyka ja, nie
    # psujac dopasowania do "5" ani do "4.5".
    # DWIE DZIURY DOMKNIETE PO POMIARZE na 19 realnych nazwach:
    #   `v` przed cyfra — "DeepSeek-V4" nie pasowal,
    #   slowo poziomu miedzy marka a numerem — "Mistral Medium 3.5" nie pasowal.
    # Lista poziomow jest ZAMKNIETA celowo: dowolne slowo daloby falszywki
    # w rodzaju "gemini is a constellation 3 stars away".
    r"\b(gpt|claude|gemini|llama|mistral|qwen|grok|deepseek|phi|command|"
    r"mythos|fable)"
    r"(\s+(medium|large|small|mini|pro|max|ultra|flash|lite|turbo|instant|"
    r"thinking|sonnet|opus|haiku))?"
    r"[\s\-]?v?[0-9]+(\.[0-9]+)?[a-z]?\b"
    r"|\bo[0-9]+(\s*-?\s*(mini|pro|preview))?\b"
    r"|\b(sonnet|opus|haiku|turbo|flash|lite)[\s\-]?v?[0-9]+(\.[0-9]+)?[a-z]?\b"
)
# JEDEN KANDYDAT, NIE TRZY — decyzja wlasciciela z 4 wrzesnia 2026
# („trzeba przykrocic, zadnych wywolan, niech pisze z tego co wie").
#
# ZMIERZONE tego dnia: na 145 opublikowanych komentarzy poszlo 771 wywolan,
# czyli 5,3 na jeden opublikowany. Trzy propozycje na kazde podejscie, a okolo
# 44% podejsc nie konczy sie niczym publikowalnym, bo model dostaje cudzy tekst,
# do ktorego nie ma co dodac, i slusznie milczy.
#
# TO SAMO ZROBIONO JUZ PRZY NOTKACH i tam jest to opisane jako najwieksza
# pojedyncza oszczednosc w calym systemie: `NOTE_CANDIDATES` zeszlo z pieciu
# do jednego, bo dodatkowe warianty tego samego zdania niczego nie dokladaly,
# a placilismy za nie i za ich sprawdzenie. Przy komentarzach nikt tego nie
# powtorzyl przez trzy tygodnie.
#
# CZEGO TO NIE RUSZA: wyszukiwanie w komentarzu ZOSTAJE wlaczone. Komentarze
# cytuja konkrety („In July 2020 Google said its Career Certificates would be
# treated as equivalent to a four-year degree"), a pisanie ich z pamieci modelu
# to dokladnie ten rodzaj zmyslania, przed ktorym broni cala reszta potoku.
# Ciecie dotyczy liczby PODEJSC, nie dostepu do zrodel.
#
# Zostawiamy pokretlo: gdyby jakosc spadla, wystarczy wrocic do 2 albo 3.
COMMENT_CANDIDATES = 1

# DLUGOSC KOMENTARZA I ODPOWIEDZI losowana osobno za kazdym razem.
# Sam prompt tego nie zalatwi: proszony o roznorodnosc model i tak osiada
# w waskim pasie (zmierzone: 40-65 slow przy prosbie o zmiennosc). Rozklad
# przechyla sie w strone KROTKICH, bo research o rozpoznawaniu botow wskazal
# jednolita dlugosc jako jeden z najmocniejszych tropow, a ludzie czesto
# odpowiadaja jednym zdaniem.
#
# (docelowa liczba slow, waga)
DLUGOSCI_WYPOWIEDZI = (
    (12, 3),    # jedno zdanie, najczestsze u ludzi
    (25, 3),
    (45, 2),
    (70, 1),    # dluzsze tylko wtedy, gdy mysl tego wymaga
)


# SPOSOB OTWARCIA, losowany tak samo jak dlugosc i z tego samego powodu.
# Zmierzone na naszych wlasnych komentarzach: SIEDEM Z DZIEWIECIU zaczynalo sie
# od "The". Model proszony o roznorodnosc i tak wpada w jeden szkielet, wiec
# wybor musi zapasc poza nim.
# PROFIL OSOBOWOSCI KOMENTUJACEGO — z wagami, bo czlowiek ma ROZKLAD reakcji,
# nie jedna.
#
# Zmierzone na dwudziestu siedmiu komentarzach: prompt oferowal cztery rozne
# ruchy i mowil „wybierz jeden", a model niemal zawsze wybieral ten sam
# i wyrazal go ta sama formula — „przyznaje ci racje, ale pominales X". Trzy
# komentarze slowo w slowo tym schematem. Pojedynczo trafne, w serii brzmi jak
# jedna osoba z jednym odruchem: wieczny korygujacy.
#
# Wlasciciel ustawil to celnie: WIECZNY KORYGUJACY i POTAKIWACZ to ta sama wada
# z dwoch stron. Obaj maja gotowa reakcje, zanim przeczytali tekst. Oba maja byc
# RZADKIE.
#
# Wagi, nie rownomierna rotacja — inaczej „rzadkie" nie byloby rzadkie.
#
# Jedyny komentarz, ktory dostal odpowiedz (1 z 27), zaczynal sie od „What
# surprised me is" — ciekawosc, nie korekta. Stad ona jest najciezsza.
POSTAWY_KOMENTARZA = {
    "CIEKAWOSC": (7, (
        "Say what genuinely caught you in the piece and what it opens up. You "
        "are not correcting anything and not claiming to know better — you "
        "noticed a thread the author left loose and you are pulling it. This is "
        "the house register: interested, specific, no verdict."
    )),
    "MECHANIZM": (6, (
        "Name the incentive, constraint or decision the post describes but does "
        "not state. The post says what happens; you say what makes it happen. "
        "This is the publication's speciality and it stands on its own — it is "
        "not a correction and must not be phrased as one."
    )),
    "KONKRET": (5, (
        "Bring one specific the author would actually want: a figure, a date, a "
        "document, a case, a precedent. Give it and stop. No framing, no lesson "
        "drawn, no telling them what it means for their argument."
    )),
    "ROZSZERZENIE": (4, (
        "Take the same mechanism somewhere the author did not go — another "
        "industry, another country, another era. The pleasure here is the "
        "unexpected match, so make the connection precise or do not make it."
    )),
    # WAGA PODNIESIONA Z 3 NA 6, 30 sierpnia 2026. Wlasciciel zapytal, czy
    # komentarze zachecaja do dyskusji. Zmierzone na 81 wystawionych: pytanie
    # zawiera 10 procent — i to nie byl dryf, tylko dokladnie ta waga (3/29).
    # System robil to, co mu kazano; kazano mu za malo.
    #
    # Szesc, nie dziesiec: komentarz konczacy sie pytaniem ZA KAZDYM RAZEM to
    # osobny podpis bota, a postawy CIEKAWOSC i ROZSZERZENIE i tak otwieraja
    # watek bez znaku zapytania. Przy szostce pyta wprost mniej wiecej co piaty.
    "PYTANIE": (6, (
        "Ask one question you actually want answered, about something the piece "
        "genuinely leaves open. Not rhetorical, not a test, not a question whose "
        "answer you are about to supply. If you would not read the reply with "
        "interest, this is not your move."
    )),
    "SPRZECIW": (2, (
        "Disagree with ONE named claim and say exactly why, carrying something "
        "concrete: a figure, a case, a counterexample. Aim at the claim, never "
        "at the author, and state it once without hedging it into mush. Rare on "
        "purpose: an account that objects to everything is as tiresome as one "
        "that agrees with everything."
    )),
    "KOREKTA": (1, (
        "The 'you got X right, but you skipped Y' move. It was the default and "
        "it became a tic — three comments word for word in this shape. It is "
        "allowed here, once in a while, when the omission genuinely changes the "
        "conclusion. Not when it merely lets you look thorough."
    )),
    "ZGODA_Z_DOPOWIEDZENIEM": (1, (
        "Agree — and earn it by adding exactly one thing the author did not "
        "say. Bare agreement is banned: 'good point', 'exactly this', 'I "
        "completely agree' add nothing to a conversation and mark an account as "
        "empty. If you have nothing to add, the correct move is silence, not "
        "applause."
    )),
}


def losowa_postawa() -> tuple[str, str]:
    """Ktora postawa dla TEGO komentarza. Wagi, nie rownomiernie."""
    import random

    nazwy = list(POSTAWY_KOMENTARZA)
    wagi = [POSTAWY_KOMENTARZA[n][0] for n in nazwy]
    wybrana = random.choices(nazwy, weights=wagi, k=1)[0]
    return wybrana, POSTAWY_KOMENTARZA[wybrana][1]


OTWARCIA = (
    "Start with the mechanism itself, no preamble.",
    "Start with a question you actually want answered.",
    "Start by naming what the piece got right, then the part it skipped.",
    "Start with a concrete example or case, and let it carry the point.",
    "Start with the objection: say plainly where you part company.",
    "Start with a number or a date that changes how the thing reads.",
    "Start mid-sentence, as if continuing a thought already in progress.",
    "Start with what surprised you, in the plainest words available.",
)


def losowe_otwarcie() -> str:
    import random

    return random.choice(OTWARCIA)


def losowa_dlugosc() -> int:
    """Ile slow ma miec ta konkretna wypowiedz."""
    import random

    dlugosci, wagi = zip(*DLUGOSCI_WYPOWIEDZI)
    return random.choices(dlugosci, weights=wagi, k=1)[0]

# Sufit dzienny. Research mówi, że trzy przemyślane komentarze tygodniowo biją
# piętnaście uprzejmych; pierwotne 15-20 dziennie było z planu sprzed danych.
# USUNIETE 2026-08-20: NOTES_PER_DAY = 5 bylo martwym duplikatem. Liczbe notek
# na dzien wyznacza dlugosc NOTE_MIX_OTHER_DAY i tylko ona. Stala kusila do
# zmiany, ktora nie zrobilaby nic.
COMMENTS_PER_DAY = 4

# Typy notek. W dniu publikacji artykułu lecą notki typu ARTYKUL z linkiem;
# w pozostałe dni — pozostałe typy, oparte na fragmentach, których artykuły
# nie zużyły. Zmierzone: konwertują notki konkretne i taktyczne, a nie
# motywacyjne; komentarze i restacki niosą dalej niż polubienia, więc notka
# dająca się z czymś nie zgodzić bije notkę, pod którą wszyscy kiwają głową.
# FORMA NOTKI — osobny wymiar od TYPU. Typ mowi, CO powiedziec; forma mowi, JAK
# to ma wygladac na ekranie.
#
# Zmierzone na wlasnych dwunastu notkach: dlugosc mamy idealna (12/12 w oknie
# 31-60 slow, zero pytajnikow), ale DZIESIEC z dwunastu to jeden zbity akapit,
# a cztery zaczynaja sie od slowa „The". Kazda notka ma ten sam ksztalt:
# rzecz, potem zaskakujacy fakt, potem przepis. Rozne tematy, jedna sylwetka —
# i wlasnie to widac w kanale jako monotonie.
#
# Zewnetrzne analizy (2,7 mln i 9,6 tys. notek) zgadzaja sie co do dwoch rzeczy:
# tekst ma byc SKANOWALNY, z lamaniem linii i zmienna dlugoscia zdan, a trzy
# kolejne linie zaczynajace sie tak samo (anafora) daja ponad trzykrotnie lepsza
# konwersje. Zadnej z tych rzeczy nie robilismy.
NOTE_FORMS = {
    'PROSTA': 'Explain the point directly. Use paragraphs where they make reading easier.',
    'KONTRAST': 'If two supported facts reveal a useful difference, explain that difference. No fixed layout is required.',
    'LISTA': 'Use a short list only when the items are genuinely distinct and clearer as a list. Choose its length from the material.',
    'LICZBA': 'If a measurement is the point, introduce it with its unit, scope and meaning. A number does not need its own line.',
    'SCENA': 'Start from a concrete situation the evidence describes, or a clearly hypothetical example. Do not invent a witnessed scene.',
    'PYTANIE': 'Ask a genuine unanswered question after enough context to understand it. Do not pretend the material has no answer when it does.',
    'ODWROCENIE': 'Explain a supported surprising difference. Name a mistaken belief only if the supplied material establishes it.',
    'ZACZEP_I_KONKRET': 'Lead with the detail that makes the subject worth understanding, then explain it. A punchline or reader assignment is optional.',
    # E25 (16.11.2026): wzor notek drugiego konta (2x zasiegu, 6,7x odpowiedzi). Porownanie, NIGDY przezycie.
    'TRZY_WIERSZE': ('Three short lines separated by a blank line, about 45-60 words in total. Line 1: the one supported '
                     'fact in plain words, under 25 words, naming its source. Line 2: an everyday comparison that makes '
                     'the fact concrete, phrased as a comparison ("it is like...", "imagine..."), never as something you '
                     'saw, did or lived. Line 3: where you stand, addressed to someone who has to act on it (a buyer, a '
                     'parent, a developer, a regulator); first person is fine. No jargon, no second example.'),
    'WYJASNIENIE': 'Explain one difficult idea step by step for a newcomer, in plain words and within the same short length. A concrete example if it helps. No required number of steps or terms.',
}

# FORMY, KTORYCH DANY TYP NIE MOZE WYKONAC — bo zadaja tego, czego typ zabrania.
#
# ZMIERZONE 5 wrzesnia 2026 na rotacji z calego roku: 730 z 1095 przydzialow
# MYSL (67%, dwa na trzy) dawalo forme wymagajaca faktu, liczby, dokumentu albo
# nazwanego decydenta — a opis typu MYSL brzmi wprost: „NO EVIDENCE CARD, and
# therefore NO FACTS: no number, no date, no named company doing a named thing,
# no study, no percentage".
#
# Forma byla losowana z dryfu dnia roku, NIEZALEZNIE od typu, i komentarz przy
# tym kodzie mowil to wprost: „po osmiu dniach kazda para typ-forma zdazy
# wystapic". Model dostawal wiec regularnie dwa polecenia, ktorych nie da sie
# spelnic naraz, i musial ktores zlamac — najczesciej zakaz faktow, bo forma
# opisuje KSZTALT, ktory widac, a zakaz jest niewidzialny.
#
# NIE ROZSZERZAM TEJ LISTY NA PODEJRZENIA. Sa tu wylacznie formy, ktore ZADAJA
# WPROST rzeczy zakazanej w typie:
#   LICZBA            „Open with the number itself"
#   LISTA             „EVERY line must carry a fact"
#   KONTRAST          „Two facts set against each other"
#   ODWROCENIE        „the record that contradicts it"
#   PYTANIE           „Deliver the whole fact first"
#   ZACZEP_I_KONKRET  „what the arrangement actually is and who decided"
#
# MYSLI zostaja SCENA (obserwacja z drugiej osoby, bez dokumentu), PROSTA
# (jeden akapit) i WYJASNIENIE (rozwiniecie mysli, nie faktu).
FORMY_NIEMOZLIWE = {
    "MYSL": frozenset({"LICZBA", "LISTA", "KONTRAST", "ODWROCENIE",
                       "PYTANIE", "ZACZEP_I_KONKRET"}),
}

NOTE_FORM_MIX = ("SCENA", "KONTRAST", "ZACZEP_I_KONKRET", "PROSTA", "LISTA",
                 "PYTANIE", "ODWROCENIE", "LICZBA", "WYJASNIENIE")

# MYSL W GLOSIE PUBLIKACJI (25.10.2026, spec §5 „MYSL"). Bylo „Reasoning and
# first-person judgment are welcome" i dwie z trzech MYSLI z prob tego dnia
# mowily „I" — konto jest anonimowa marka redakcyjna (ADR-018), wiec „ja" bez
# osoby za nim to persona, a nie glos. Zostaje zdanie z wlasnym stanowiskiem,
# tylko w liczbie mnogiej publikacji. Analogia, bo MYSL nie ma faktow, a cos musi
# dac czytelnikowi zrozumienie zamiast samej opinii. Brak cyfr i nazw serii
# pilnuje KOD (`stages.bramka_mysli`), nie ten opis.
NOTE_TYPES = {
    'MYSL': 'An editorial view, a genuine open question, or a clearly hypothetical situation. There is no evidence card: do not assert checkable events, figures, company actions or shared personal experiences. Give a judgment in the publication\'s voice — we, our view, our bet — never I or my. Use one everyday analogy that preserves how the real thing works.',
    'ARTYKUL': 'A supported point from our article, understandable on its own. The publishing code adds its link. Do not reduce the note to an advertisement.',
    'CIEKAWOSTKA': 'Explain a documented finding and why it matters. It can be useful without overturning a myth or criticising anyone.',
    'DYSKUSJA': 'Offer a reasoned position or a genuine question grounded in the evidence. Let readers see what the judgment depends on.',
    'SPROSTOWANIE': 'Correct a claim actually present in the material and explain the difference. If no mistaken claim is documented, explain the finding directly instead of inventing one.',
}

# Strefa czasowa publikacji. Liczy się strefa CZYTELNIKÓW, nie właściciela:
# konto jest anglojęzyczne, więc publiczność jest głównie amerykańska, a dane
# o godzinach pochodzą z czasu wschodnioamerykańskiego. Właściciel mieszka
# w Rumunii (EET/EEST), czyli najlepsze okno — niedziela 6:00 ET — wypada
# u niego w niedzielę o 13:00. Agent i tak chodzi z harmonogramu.
PUBLISH_TIMEZONE = "America/New_York"

# NAJGORSZE OKNO — I TO JEST STALA EGZEKWOWANA, nie zapis ustalen.
# `pora_na_publikacje` odmawia publikacji w tych godzinach, wiec miedzy 12:00
# a 13:59 u czytelnikow agent nie wystawia ANI notek, ANI komentarzy. To dwie
# z szesnastu godzin okna, codziennie.
#
# Stala stala wczesniej w bloku opisanym jako „NIE SA UZYWANE PRZEZ ZADNA LINIE
# KODU" i to bylo grozne w konkretny sposob: kto uwierzylby temu komentarzowi
# i skasowal ja jako martwa, dostalby NameError w `pora_na_publikacje`, czyli
# w funkcji wolanej na poczatku KAZDEGO przebiegu dnia. Komentarz mowil tez
# „agent wystawia notki rownomiernie w calym oknie 6-22 ET" — nieprawda
# wlasnie z powodu tej stalej.
# OD 31 SIERPNIA 2026 NIE JEST BRAMKA, tylko adnotacja w logu — patrz
# `pora_na_publikacje`. Blokowala codziennie przebieg o 17:00 UTC (13:00 ET),
# czyli jeden z pieciu, a stala na badaniu, ktoremu przeczy inne badanie w tym
# samym pliku.
WORST_NOTE_HOURS = (12, 13)  # ET — TYLKO ADNOTACJA, nie blokada

# UWAGA: DWIE PONIZSZE STALE NIE SA UZYWANE PRZEZ ZADNA LINIE KODU.
# Agent nie wazy notek wedlug tych godzin ani dni — rozklada je losowo
# w oknie OKNO_PUBLIKACJI_ET z pominieciem WORST_NOTE_HOURS wyzej.
#
# To nie jest usterka do cichego naprawienia, bo NASZE WLASNE ZRODLA SIE NIE
# ZGADZAJA: ponizsze dane mowia, ze najlepsze jest 6-8 rano czasu nowojorskiego,
# a research z 18 sierpnia wskazywal 19:00-22:00 UTC, czyli 15:00-18:00 ET.
# Zanim cokolwiek zacznie wazyc godziny, trzeba rozstrzygnac ktore z tych
# dwoch. Do tego czasu stale zostaja jako ZAPIS USTALEN, wyraznie oznaczony
# jako nieuzywany — patrz `test_martwe_sygnaly.py`.
BEST_NOTE_HOURS = (6, 7, 8)  # ET — NIEUZYWANE
BEST_NOTE_DAYS = ("sunday", "saturday")  # NIEUZYWANE

# TWARDE OKNO PUBLIKACJI, w czasie CZYTELNIKOW. Agent wystawil notki o 03:57
# i 04:00 UTC — czyli 23:57 i polnoc w Nowym Jorku. Tekst wrzucony, gdy
# publicznosc spi, nie znika, ale traci pierwsze godziny widocznosci, a wlasnie
# one decyduja o zasiegu w kanale.
#
# Zegar mozna przestawic i reczne uruchomienie i tak by go ominelo, wiec zasada
# siedzi w KODZIE, nie w harmonogramie.
OKNO_PUBLIKACJI_ET = (6, 22)        # wolno od 6:00 do 21:59 czasu nowojorskiego
WORST_NOTE_DAYS = ("monday", "friday")

# Rozkład na tydzień: pięć notek dziennie, dzień publikacji artykułu ma własny.
# Ile notek promuje jeden artykul i przez ile dni. Decyzja wlasciciela z 20
# sierpnia: TRZY, po jednej dziennie, trzy dni z rzedu ZARAZ po artykule.
# Kilka linkow w jeden dzien to nie promocja, tylko natret; trzy przez trzy dni
# to trzy osobne szanse na trafienie kogos, kto akurat patrzy w kanal.
#
# Bylo piec. Zeszlo do trzech razem ze zmiana kolejnosci: promujemy NAJSWIEZSZY
# artykul, nie najdawniej wstawiony (patrz `artykul_do_promocji`). Przy pieciu
# dniach i artykule tygodniowo kolejka nie nadazala i swiezy tekst czekal za
# starszymi z zimnym juz linkiem.
NOTEK_PROMUJACYCH = 3

# PO ILU DNIACH ARTYKUL PRZESTAJE BYC PROMOWANY, nawet jesli nie wybral swoich
# trzech notek. `artykul_do_promocji` sam nazwal ten problem w docstringu —
# „link juz zimny, artykul dawno zepchniety w dol kanalu" — ale nazwal go tylko
# w komentarzu. W kodzie nie bylo zadnej daty waznosci, wiec artykul z
# niewybranym dniem czekal w kolejce w nieskonczonosc.
#
# Zmierzone 26 sierpnia na produkcji: w kolejce lezaly cztery teksty z epoki
# przedmiotow codziennych (jajka, okno w samolocie, szampon, kod na butelce),
# dwa z nich z niewybranymi dniami. Po wyczerpaniu biezacego artykulu kanal o AI
# wystawilby notke promujaca artykul o szamponie sprzed tygodnia.
#
# Siedem dni, nie trzy: przydzial to trzy dni Z RZEDU zaraz po publikacji, ale
# dzien potrafi wypasc (cichy dzien, wyczerpany limit notek), wiec okno musi
# miec zapas na nadrobienie. Tydzien miesci trzy dni plus cztery na poslizg i
# konczy sie, zanim link zdazy ostygnac.
OKNO_PROMOCJI_DNI = 7

# DZIEN, W KTORYM KONTO PRZESTALO BYC PISMEM O PRZEDMIOTACH CODZIENNYCH.
#
# Nie jest to data historyczna dla ozdoby — czyta ja `wez_kandydatow`. Indeks
# kandydatow przetrwal przeprowadzke i trzyma material obu pism naraz. Zmierzone
# 30 sierpnia 2026 na 119 wolnych kandydatach:
#     do 24 sierpnia   65 pozycji, z tego 1 o AI
#     od 25 sierpnia   54 pozycje, z tego 46 o AI
# Rozdzial jest ostry, wiec data dziala jak filtr, a nie jak przyblizenie.
#
# TA SAMA KLASA WADY, CO SZAMPON W KOLEJCE PROMOCYJNEJ: rzeczy z poprzedniego
# pisma nie znikaja same, tylko czekaja w kolejce, az cos po nie siegnie.
DATA_PRZESTAWIENIA = "2026-08-25"

# Jaka czesc banku moze niesc znacznik „na artykul".
#
# Pytany po kolei „czy to unioslo by artykul", model mowi tak prawie zawsze —
# ta sama degeneracja, co przy notach. Zmierzone na dwoch partiach: 7 z 13
# (54%) i 14 z 21 (67%), przy prompcie mowiacym wprost „wiekszosc kandydatow
# to notki". Znacznik u dwoch trzecich banku nie niesie informacji, a decyduje,
# co idzie na DROZSZA sciezke.
#
# Jedna trzecia nie jest wrozeniem: przy piecu notkach dziennie i artykule co
# kilka dni nawet tyle jest zapasem z gora. Kto ma niesc — rozstrzyga ranking.
BANK_UDZIAL_ARTYKULOW = 0.33


# --- BANK POMYSLOW: BUFOR, NIE MAGAZYN --------------------------------------
#
# Wlasciciel, 30 sierpnia: „nie moze byc tak, ze mamy za duzo tematow w banku,
# bo sie okaze, ze po czasie beda same stare tematy dawac, bo wszystko bedzie
# z banku szlo, bo sie nazbieralo".
#
# Ryzyko jest prawdziwe i sam je stworzylem, podlaczajac bank. Uzupelnianie
# rusza dopiero, gdy bank pustoszeje — wiec przy duzym zapasie `znajdz_
# ciekawostki` nie odpala sie NIGDY i zaden nowy temat nie wchodzi. Ranking
# sortuje po sile, wiec mocny temat sprzed dwoch tygodni bezterminowo
# wyprzedza slabszy, ale DZISIEJSZY. Bank kostnieje.
#
# Zmierzone: bank mial 53 wolne pozycje przy zuzyciu pieciu na dobe. Dziesiec
# dni zapasu — dokladnie ten stan.
#
# SUFIT ZAPASU. Powyzej tej liczby nie szukamy nowych faktow. Cztery doby
# to dosc, zeby wiekszosc przebiegow nie placila za szukanie, i za malo, zeby
# bank zaczal zyc wlasnym zyciem. Oszczednosc i tak zostaje: bez banku kazdy
# z pieciu przebiegow placil za wlasne szukanie.
BANK_MAKS_WOLNYCH = 20

# ILE RAZY NA DOBE WOLNO DOBIERAC MATERIAL DO BANKU.
#
# Bylo: przy kazdym z pieciu przebiegow. Zmierzone 1 wrzesnia 2026 na
# produkcji: srednio 266 517 tokenow wejscia i 14,6 wyszukan w sieci na jedno
# wywolanie, 46 wywolan przez osiem dni — okolo 13,6 USD miesiecznie, przy
# banku, w ktorym 58 z 69 pozycji lezalo NIEUZYTYCH.
#
# Sufit banku (`BANK_MAKS_WOLNYCH`) mial to zatrzymywac i przez trzy dni nie
# zatrzymal ANI RAZU, bo obchodzila go regula o wielkim wydarzeniu — a
# wydarzeniem bylo za kazdym razem to samo: premiera GLM 5.3 sprzed kilku dni.
# PODNIESIONE Z 1 NA 2 razem z przejsciem na dziesiec notek dziennie
# (3 wrzesnia 2026). Rachunek, ktory to wymusza: dziesiec notek zjada dziesiec
# tematow na dobe, a jedno dobieranie oddaje osiem faktow, z ktorych po odsiewie
# swiezosci zostaje okolo pieciu. Przy jednym szukaniu bank chudl by o piec
# dziennie i pusty bylby po pieciu dobach — czyli wrocilby dokladnie ten problem,
# ktory 2 wrzesnia konczyl dzien na trzech notkach.
#
# Czego to NIE cofa: nadmiaru z 1 wrzesnia. Wtedy bylo piec szukan na dobe przy
# banku z 58 nieuzytymi pozycjami, bo obchodzila limit regula o wielkim
# wydarzeniu. Dzis sufit banku dziala, niewydane wracaja do puli, a odsiew nie
# wpuszcza wariantow tego samego — wiec dwa szukania odpowiadaja realnemu
# zuzyciu, a nie apetytowi.
#
# Koszt: okolo 0,078 USD za szukanie, czyli plus 2,4 USD miesiecznie.
# PODLOGA BANKU — decyzja wlasciciela z 3 wrzesnia 2026: „musi byc jakis
# straznik, ktory powie, ze minimalna ilosc to 15 tematow".
#
# CZEGO BRAKOWALO. Bank mial SUFIT (`BANK_MAKS_WOLNYCH` — nie dokladaj powyzej)
# i LIMIT PROB (`SZUKANIE_BANKU_NA_DOBE` — nie szukaj czesciej), a nie mial
# nic, co KAZE dobrac, gdy jest pusto. Uzupelnianie odpalalo sie przy okazji
# pisania notek i tylko dwa razy na dobe, niezaleznie od tego, czy w banku
# leza dwa tematy czy dwadziescia.
#
# ZMIERZONE tego samego wieczora: bank spadl do SZESCIU wolnych faktow przy
# dziesieciu notkach dziennie, czyli ponizej jednej doby zapasu — a limit
# dobowy byl juz wyczerpany i nic nie mialo prawa go uzupelnic do rana.
#
# LICZBY Z POMIARU, nie z glowy: jedno szukanie oddaje 4-7 przyjetych faktow
# (zmierzone na osmiu przebiegach) i kosztuje okolo 0,13 USD. Podloga 15 to
# okolo poltorej doby zapasu przy dziesieciu notkach — dosc, zeby jeden
# nieudany research nie zatrzymal konta, i za malo, zeby bank zamienil sie
# w magazyn starych tematow (przed tym broni sufit 20 i termin 30 dni).
BANK_MIN_WOLNYCH = 15

# SUFIT PROB NA DOBE, gdy bank jest pod podloga. Bez niego zepsute szukanie
# (takie jak 3 wrzesnia: 23 zapytania, 513 tys. tokenow, ZERO faktow)
# probowaloby w kolko przy kazdym przebiegu i przepalilo dobowy budzet.
# Piec prob po ~0,13 USD to najgorszy przypadek 0,65 USD na dobe i tylko
# w dniu, w ktorym bank naprawde jest pusty.
SZUKANIE_BANKU_MAKS_PROB = 5

# JEDNO SZUKANIE NA DOBE — z powrotem, 7 wrzesnia 2026, razem z zejsciem
# z dziesieciu notek na trzy. Dwa weszly 3 wrzesnia WYLACZNIE dlatego, ze
# dziesiec notek zjadalo bank szybciej, niz jedno dobieranie go napelnialo.
#
# ARYTMETYKA, ktora za tym stoi — zmierzona na produkcji 7 wrzesnia:
#
#     bank produkuje                 ~17 faktow na dobe
#     przy 3 notkach schodzi           3 na dobe
#     lezy niewydanych               131 (z tego 54 naprawde nowych)
#     JUZ PRZETERMINOWANYCH           23 ze 131, czyli 18%
#     koszt szukania materialu      0,42 USD/dobe = 12,70 USD/miesiac
#         (curiosity 0,28 + bank 0,10 + parowanie 0,05)
#
# Przy trzech notkach dwa dobierania na dobe produkowalyby PIEC RAZY wiecej
# materialu, niz konto jest w stanie wydac — a `BANK_MAKS_DNI` wynosi 7, wiec
# nadwyzka nie czeka, tylko UMIERA. Placilibysmy za fakty, ktore z gory nie
# maja szansy wyjsc.
#
# DLACZEGO SUFIT BANKU ZOSTAJE BEZ ZMIAN. `BANK_MAKS_WOLNYCH` = 20 przy trzech
# notkach starcza na 6,7 doby, a termin waznosci mija po 7 — te dwie liczby
# schodza sie prawie dokladnie. Przy dziesieciu notkach sufit starczal na dwa
# dni i to on wymuszal drugie dobieranie. Wiec nie sufit byl zly, tylko tempo.
SZUKANIE_BANKU_NA_DOBE = 1

# JAK DLUGO TO SAMO WYDARZENIE NIE OTWIERA FURTKI DRUGI RAZ.
#
# Wlasciciel: „chce napisac o tym w tym samym dniu, max dzien po". Dwie doby
# pokrywaja to okno dokladnie. Po nich ten sam rdzen moze wrocic — jesli
# temat naprawde odzyl, zasluguje na drugie podejscie.
WYDARZENIE_WAZNE_DNI = 2
# ILE RAZY PROBUJEMY DOBRAC MATERIAL DO JEDNEGO WYDARZENIA, zanim uznamy je za
# zamkniete mimo braku materialu. Od 2 wrzesnia 2026 furtke zamyka SKUTEK, nie
# zamiar — a bez tego licznika wydarzenie, przy ktorym szukanie pada w kolko,
# otwieraloby ja przy kazdym z pieciu przebiegow dziennie. To dokladnie ta
# petla kosztowa, ktora 1 wrzesnia kosztowala 13,6 USD miesiecznie.
WYDARZENIE_PROB_MAKS = 3

# TERMIN WAZNOSCI W BANKU, liczony od dnia dopisania — osobny od wieku ZRODLA.
# To sa dwa rozne pytania: dokument kontrolny mowi, czy fakt jest nadal
# prawdziwy, a to mowi, czy jest jeszcze AKTUALNY jako temat. Fakt o modelu
# sprzed tygodnia bywa prawdziwy i martwy zarazem — korpus kanalow obraca sie
# w dniach, wiec tydzien to w tej dziedzinie zamierzchlosc.
BANK_MAKS_DNI = 7

# SWIEZOSC TEMATU — wlasciciel 27.09.2026: „maja byc swieze notki".
#
# Zmierzone tego ranka na produkcji: wolne fakty w banku staly na zrodlach
# sprzed 2-8 dni, bo termin w banku liczyl sie od DOPISANIA (7 dni), a zrodlo
# moglo miec juz wtedy tydzien — prog wieku zrodla wynosil 30 dni. Jeden zegar
# dla calego banku (notki, artykul z puli, serie): fakt, ktorego STRONA ZRODLOWA
# ma wiecej dni niz ten prog, jest po terminie. Podloga banku (15, decyzja
# wlasciciela) liczy wiec tylko swieze tematy — dobieranie rusza, gdy swiezych
# brakuje, a nie wtedy, gdy bank jest pelen starych.
MAKS_WIEK_TEMATU_DNI = 3

# Spizarnia skauta bierze teksty z tych samych dni, bo `source_date` faktu to
# data strony, z ktorej go wyjal. Starsze teksty wchodza TYLKO wtedy, gdy
# swiezych nie starczy nawet na polowe spizarni — pusta spizarnia to platne
# szukanie w sieci, a to kosztuje wiecej niz caly przebieg.
MAKS_WIEK_SPIZARNI_DNI = MAKS_WIEK_TEMATU_DNI

# FALA I PREMIERA — wlasciciel: „chce napisac o tym w tym samym dniu, max dzien
# po". Wykrywacz liczyl fale z czterech dni, wiec te same fale (Opus 5.5, Grok
# 4.7, Gemini 3.8) otwieraly furtke skauta w KAZDYM przebiegu 26.09: trzy platne
# szukania na dobe przy regule jednego, a bank urosl ponad sufit (27 przy 20).
WYDARZENIE_SWIEZOSC_DNI = 1

# RADAR CIEKAWOSCI I KARTA GLEBI — wlasciciel 27.09.2026: „chce pisac ciekawe
# notki", „miec system, ktory wylapuje to", „system glebokosci danych".
# Opis i pomiary: `radar.py`, `glebia.py`,
# `docs/SWIEZOSC_KOSZT_ZRODLA_2026-09-27.md`. Wylacznik na wypadek, gdyby
# ktores z nich psulo przebieg — oba zawodza na pusto i tak.
RADAR_WLACZONY = True
GLEBIA_WLACZONA = True
# Niesztandarowy wniosek przed pisaniem notki (`stages.wniosek`).
WNIOSEK_WLACZONY = True

# MIESZANKA DNIA. Ostatnia pozycja to MYSL — notka bez zadnego dowodu.
#
# Powod jest w NOTE_TYPES przy samym typie: wszystkie pozostale wymagaja karty
# dowodowej, a konta, ktore wlasciciel wskazal jako wzor, zbieraja rozmowe
# notkami bez ani jednego faktu. Jedna na dzien, nie wiecej — wlasciciel
# powiedzial wprost "nie maja byc wszystkie takie", i ma racje: feed samych
# rozmyslan bez pokrycia to inne konto, nie nasze.
# MIKS DNIA ARTYKULU — SKROCONY RAZEM Z TAMTYM, mimo ze jest MARTWY.
#
# `run.py` nie podaje `dzien_artykulu` ani razu, wiec `notki_dnia` zawsze
# bierze `NOTE_MIX_OTHER_DAY`; promocja dziala inaczej, nadpisujac `typy[0]`
# na „ARTYKUL". Zostawienie tu pieciu pozycji byloby wiec minA: pierwsze
# wlaczenie tej galezi wskrzesiloby stary wolumen i nikt by nie skojarzyl
# dlaczego. Dlugosc trzyma sie tamtej, a MYSL wypada z tego samego powodu.
NOTE_MIX_ARTICLE_DAY = ("ARTYKUL", "CIEKAWOSTKA", "SPROSTOWANIE", "MYSL")

# KSZTALTY NOTKI TYPU MYSL. Losowane w kodzie i podawane jako PRZYDZIAL.
#
# Powod jest zmierzony: opis typu wymienial pytanie i obserwacje jako dwie
# mozliwosci, a model wybral obserwacje SZESC RAZY NA SZESC i szesc razy
# zaczal od slowa "I". Notki byly dobre, ksztalt byl jeden.
#
# To ta sama choroba, co samooceny wracajace zawsze 1.0 i watki zawsze po
# szesc — postawiony przed wyborem, model zbiega do stalej. I to samo
# lekarstwo, co przy ruchu koncowym artykulu i formie notki: losowac w kodzie.
#
# Notka wlasciciela z pietnastoma komentarzami — najwiecej ze wszystkiego, co
# pokazal — byla PYTANIEM. Czyli ksztaltem, ktorego model nie wybral ani razu.
KSZTALTY_MYSLI = {
    'PYTANIE': 'Consider a genuine open question and the alternatives that matter. Do not force a question if a statement explains the idea better.',
    'OBSERWACJA': 'Consider an observation about the idea. Do not claim everyone has felt it or invent your own experience.',
    'TEZA': 'Consider a clear position with its reason and any material uncertainty. Provocation is optional.',
    'CUDZE_ZDANIE': 'Consider a possible opposing argument fairly. Without a source, frame it as hypothetical, never as something a real person said.',
}


def losowy_ksztalt_mysli() -> str:
    """Ktory ksztalt dostaje ta MYSL. Losowany, bo wybor zbiega do stalej."""
    import random
    return random.choice(list(KSZTALTY_MYSLI))
# TRZY NOTKI NA DOBE ZAMIAST DZIESIECIU — decyzja wlasciciela, 7 wrzesnia 2026.
# Liczba notek na dobe to DLUGOSC TEJ KROTKI i tylko ona.
#
# POWOD WLASCICIELA, doslownie: „lepiej zrobic 3 ale mocne i dobre niz 10
# rozmytych". Dziesiec weszlo 3 wrzesnia i nie przynioslo tego, po co weszlo.
#
# UCZCIWIE O DANYCH: pomiar z 6 wrzesnia NIE ROZSTRZYGNAL tego pytania.
# Notka zbiera zasieg przez TRZY DNI (1 dzien 7,1 wyswietlenia, 3 dni 28,5,
# 6 dni 54,0), wiec po odsianiu mlodych zostawalo PIEC notek z okresu po
# podwojeniu — probka, na ktorej nie wolno niczego orzekac. To jest decyzja
# wlasciciela oparta na tym, co widzi na koncie, a nie wniosek z tabeli;
# zapisuje to tak, zeby nikt za miesiac nie szukal pomiaru, ktorego nie ma.
#
# DLACZEGO WYPADLA MYSL, a nie ktorys z pozostalych. Zmierzone na notkach
# co najmniej dwudniowych (`typ` zapisujemy dopiero od niedawna, wiec probki
# sa male i to jest trop, nie dowod):
#
#     typ            n   wysw   polub   odpowiedzi   ODWIEDZINY   ze skutkiem
#     CIEKAWOSTKA    7   26,4    2,43       0,57         0,43          43%
#     DYSKUSJA       4   23,0    4,50       0,50         0,25          50%
#     SPROSTOWANIE   5   28,6    4,00       0,40         0,20          40%
#     MYSL           5   28,8    3,20       0,60        *0,00*         20%
#
# MYSL ma ZERO odwiedzin profilu na piec notek i najnizszy udzial pozycji
# z jakimkolwiek skutkiem. Odwiedziny profilu to jedyny sygnal kroku PRZED
# subskrypcja, jaki panel oddaje. MYSL jest tez JEDYNYM typem bez karty
# dowodowej — nie stoi na fakcie — wiec przy poleceniu „mocne i dobre"
# wypada pierwszy. Przy trzech notkach zostawienie jej znaczyloby awans
# z 20% dnia na 33%, czyli dokladnie odwrotnie, niz mowi pomiar.
#
# Zostaja trzy typy stojace na fakcie, po jednym na dobe. Rotacja form
# (`NOTE_FORM_MIX`) przesuwa sie z dnia na dzien, wiec ten sam typ nie ma
# tego samego ksztaltu dwa dni z rzedu.
#
# CO SIE PRZEZ TO ZMIENIA POZA LICZBA — trzy rzeczy, wszystkie sprawdzone:
#
#  1. PROMOCJA ARTYKULU URASTA DO JEDNEJ TRZECIEJ DNIA. `notki_dnia`
#     nadpisuje `typy[0]` na „ARTYKUL", gdy jest co promowac, przez
#     `NOTEK_PROMUJACYCH` dni z rzedu. Przy dziesieciu notkach to bylo 10%
#     doby, przy trzech jest 33%.
#  2. CZESC SERII TEMATYCZNEJ TEZ ZAJMUJE JEDNA TRZECIA (patrz `seria.py`).
#     W dniu promocji artykulu zostaje wiec jedna notka „zwykla".
#  3. ALARM O BRAKUJACYCH NOTKACH STOI DOKLADNIE NA GRANICY.
#     `norma.MIN_PLAN_DZIENNY_DO_ZNAKU` wynosi 3, a warunek jest `>=`, wiec
#     przy planie 3 wykrzykniki jeszcze dzialaja. SKROCENIE TEJ KROTKI DO
#     DWOCH WYCISZYLOBY JE PO CICHU — jest to napisane wprost w `norma.py`
#     i pilnowane przez `tests/test_dzien_awarii.py`.
#
# 25.10.2026 — CZTERY NOTKI, MYSL WRACA (decyzja wlasciciela, plan naprawczy po
# porownaniu calej historii obu kont). Przy trzech notkach dziennie od 7.09 i
# rosnacej dlugosci zasieg NIE spadl trzykrotnie, a drugie konto zbiera go
# krotkimi myslami i dyskusjami. Zero odwiedzin profilu przy MYSL z wrzesnia to
# piec notek — trop, nie dowod. Dzien = do trzech katow serii sledczej
# (`sledztwo.PRZESLAN_NA_DOBE`, zastepuja typ miejsca) plus zwykla notka.
NOTE_MIX_OTHER_DAY = ("CIEKAWOSTKA", "DYSKUSJA", "SPROSTOWANIE", "MYSL")

# KTO PISZE NOTKI — decyzja wlasciciela z 7 wrzesnia 2026: „zostaw Opusa".
#
# Naprzemiennosc weszla 3 wrzesnia jako SLEPA PROBA: polowa notek Opusem,
# polowa DeepSeekiem, z parzystoscia przesuwana co dobe, zeby pisarz nie
# przywiazal sie do rodzaju notki. Dzialala poprawnie — zmierzone po dniach:
# 6/5, 9/11, 4/4, 3/4.
#
# CO PROBA ZDAZYLA POWIEDZIEC (notki co najmniej 2-dniowe, 10 wobec 9 sztuk):
# zasiegi NIE DO ODROZNIENIA. Mediana 23 wobec 26 wyswietlen, zakresy 16-36
# wobec 18-38 — nakladaja sie prawie calkowicie.
#
# DLACZEGO MIMO TO JA KONCZYMY. Notki zeszly wlasnie z dziesieciu na trzy, wiec
# probka rosnie TRZY RAZY WOLNIEJ: na rozstrzygniecie trzeba by okolo pieciu
# miesiecy. Proba, ktora konczy sie za pol roku, nie jest proba, tylko podatkiem
# od niepewnosci.
#
# CENA TEJ DECYZJI, policzona na kosztach PO wrzesniowej zmianie `effort`:
#
#     Opus      0,04257 USD za notke   (848 tokenow wyjscia)
#     DeepSeek  0,01157 USD za notke   (4866 tokenow — reszta to rozumowanie)
#
# Przy trzech notkach: 0,128 USD/dobe zamiast 0,081, czyli 3,83 zamiast 2,44
# USD miesiecznie. Zaplata za pewnosc wynosi 1,4 USD na miesiac przy suficie 40.
#
# CO TRACIMY, i to trzeba powiedziec wprost: nie dowiemy sie juz, czy DeepSeek
# pisal rownie dobrze. Mechanizm zostaje jednak nietkniety — dopisanie
# `"note_tani"` do tej krotki wznawia slepa probe jednym slowem.
PISARZE_NOTEK = ("note",)

# --- zachowanie spoleczne: widelki, nie stale liczby -------------------------
# Stala liczba dziennie wyglada jak robot, bo czlowiek nie ma normy. Losujemy
# w tych granicach, osobno na kazdy dzien.
#
# UCZCIWIE O POCHODZENIU TYCH LICZB: Substack nie publikuje swoich limitow.
# To NIE sa zmierzone progi, tylko tempo aktywnego czlowieka. Sa celowo niskie,
# bo kosztem przesady nie jest ostrzezenie, tylko utrata konta, na ktorym stoi
# caly projekt. Podniesiemy je dopiero, gdy zobaczymy wlasne dane.
# PRZEJRZANE NA WLASNYCH DANYCH 2026-08-20 (piec dni dziennika). Do tej pory
# byly to liczby wziete z wyobrazenia o tempie czlowieka. Teraz wiemy, ile
# agent NAPRAWDE robi, i widelki maja to opisywac, a nie zyczyc sobie tego.
#
# Budzet, ktorego nigdy nie da sie wydac, nie jest budzetem: klamie w logu,
# psuje dzielenie normy na przebiegi i ukrywa, ze jakis blok w ogole nie chodzi.
#
#   zmierzone (srednia z 5 dni)   bylo w konfiguracji   ustawiam
#   lajki        9,6              12-20                 10-16
#   komentarze   7,0              15-20                 8-12
#   obserwacje   0,0 (!)          30-44/mies            10-16/mies (1 wrzesnia)
#   subskrypcje  ~0,8/dzien       6-12/mies             12-20/mies (1 wrzesnia)
#   restacki     0,4              2-4/dzien             1-2/dzien
#
# WYKRZYKNIK PRZY OBSERWACJACH BYL JEDYNYM PRAWDZIWYM SYGNALEM W TEJ TABELI
# i przez trzy dni nikt nie umial go odczytac. 23 sierpnia wpisano tu „0 (nie
# ma przycisku)" — na podstawie prawdziwego pomiaru i falszywego wniosku —
# i wykrzyknik zniknal razem z problemem. 1 wrzesnia 2026 widelki wracaja;
# powod stoi przy samej stalej `FOLLOW_MIESIECZNIE`.
# 4.10.2026 (decyzja wlasciciela: NIE jak drugi bot): ZERO polubien. Zmierzone na
# NIE: 385 polubien z uchwytem dalo JEDNA osobe, ktora pozniej zaobserwowala nas
# lub zasubskrybowala (0,3%), a obserwacje i subskrypcje ok. 5%. Polubienie nic
# nie kosztuje w modelu, ale zjada rytm przebiegu, ktory teraz idzie na
# komentarze i ruch wychodzacy.
LAJKI_DZIENNIE = (0, 0)
# Osiemnascie komentarzy dziennie pod cudzymi tekstami to nie jest tempo
# czytelnika, tylko podpis bota — i kosztuje najwiecej po pisaniu, bo kazdy to
# trzy warianty plus sprawdzenie faktow, okolo trzech centow. Przy dwunastu
# dziennie wychodzi ~11 USD miesiecznie samych komentarzy.
#
# PODNIESIONE 30 sierpnia 2026 decyzja wlasciciela z (8, 12) do (15, 23).
# Rachunek kosztu zostaje wazny — okolo trzech centow za komentarz, wiec przy
# dziewietnastu dziennie to ~17 USD miesiecznie. Zmienil sie natomiast argument
# o „podpisie bota": nie chodzi o LICZBE, tylko o ODSTEPY. Osiemnascie
# komentarzy przez czternascie godzin to czytelnik; osiemnascie w kwadrans to
# maszyna. Dlatego razem z ta zmiana odstep komentarza poszedl z 3-8 na 5-15
# minut (patrz ODSTEPY) i doszly dwa przebiegi na dobe — bez tego norma nie
# miala gdzie sie zmiescic w czasie.
# NIEAKTUALNE OD 2 WRZESNIA 2026 stalo tu: „0 jest dozwolone: milczenie bije
# slaby komentarz". Zmierzone na dzienniku systemowym za 18 dni: 60 kandydatow
# na 588 zamilklo, ZERO z realnego powodu — ani jednego posta po innym jezyku,
# ani jednej proby sterowania kontem, ani jednego golego emoji. Wszystkie 60 to
# „to aforyzm, nie ma z czym dyskutowac", a osiem celow przepadlo przez to
# w calosci. Cisza jest teraz dopuszczona w pieciu wyliczonych przypadkach
# (`prompts/komentarz.md`), a nie jako domyslna odpowiedz.
# ZEJSCIE Z 15-23 NA OKOLO OSIEM — decyzja wlasciciela z 2 wrzesnia 2026,
# wykonana 3 wrzesnia po tym, jak doba pierwszy raz zamknela sie w normie.
#
# Powod jest zmierzony, nie estetyczny. Osiemdziesiat dwa komentarze przez
# dziewiec dni (25.08-02.09) daly PIEC odpowiedzi; notki w tym samym czasie
# 0,43 odpowiedzi na sztuke, czyli siedem razy wiecej. Panel Substacka
# przypisal wszystkie zapisy NOTKOM — komentarz nie pojawil sie jako zrodlo
# ani razu. Przy 0,059 USD za komentarz osiemnascie dziennie kosztuje 32 USD
# miesiecznie, osiem kosztuje 14.
#
# CZEGO TA LICZBA NIE MOWI: zasiegu komentarzy nie znamy i nie mozna go tu
# wliczyc. Substack oddaje karty zasiegu dla DZIEWIECIU komentarzy na
# dziewiecdziesiat jeden — reszta nie jest liczona przez nikogo, wiec „malo
# wyswietlen" znaczy „nikt nie policzyl", a nie „nikt nie zobaczyl".
# Ciecie stoi na odpowiedziach i na przypisaniu subskrypcji, bo tylko te dwie
# rzeczy sa mierzalne.
#
# PRZEDZIAL, NIE STALA: rytm ma nie wygladac jak maszyna, wiec dobowy przydzial
# losuje sie z 7-9 i srednio daje osiem.
# 4.10.2026 (decyzja wlasciciela: NIE jak drugi bot): z (7, 9) do (14, 20),
# stopniowo przez `RAMPA_AKTYWNOSCI`. Argument kosztowy z 30 sierpnia (trzy centy
# na komentarz) jest nieaktualny: komentarz pisze dzis tani model i bez
# sprawdzania faktow. Przydzial to N pod artykulami + N//2 pod notkami (miejsc
# jest ok. 1,5 N), a ile z nich sie zapelni, zalezy od puli zywych celow, ktora
# ta zmiana poszerza (kanal stronami); realizacje pokaze licznik `wolumeny`.
KOMENTARZE_DZIENNIE = (14, 20)
# ZEROWANE 2026-08-23, PRZYWROCONE 2026-09-01 — BO WNIOSEK BYL FALSZYWY.
#
# Stalo tu `(0, 0)` z uzasadnieniem „Substack zdjal Follow ze stron
# profilowych". POMIAR, NA KTORYM TO STALO, BYL PRAWDZIWY: na szesciu profilach
# slowo „Follow" nie wystepowalo w HTML ani razu i nie bylo go tez na
# `/@kto/notes`. FALSZYWY BYL WNIOSEK. Przycisk jest — siedzi w menu pod
# kolkiem „..." obok „Subscribe" i „Message", a to menu Substack dorysowuje
# DOPIERO PO KLIKNIECIU. W HTML zamknietej strony nie ma go i byc nie moze,
# wiec tamten pomiar nie mogl go zobaczyc.
#
# Zmierzone ponownie 2026-09-01 na zywej sesji, na szesciu profilach: menu
# oddaje „Follow" tam, gdzie nie obserwujemy, i „Unfollow" tam, gdzie juz
# obserwujemy. Etykiety w obu jezykach i lista sprawdzonych profili stoja
# przy `browser.obserwuj_profil`.
#
# Zero kosztowalo dziewiec dni bez ani jednej obserwacji, a najgorsze bylo to,
# ze nie wygladalo na awarie: `norma.NIEWYKONALNE` tlumaczylo je tym samym
# nieprawdziwym zdaniem.
#
# WIDELKI NIE SA POWROTEM DO STANU SPRZED WYCOFANIA — to swiadome
# podniesienie, decyzja wlasciciela z 1 wrzesnia 2026. Prawdziwa historia
# tej stalej z `git log -S`: (10,20) -> (20,30) w `227c266` 20 sierpnia ->
# (0,0) w `ca55ce0` 23 sierpnia przy wycofaniu. Czyli ostatnia wartoscia,
# ktora NAPRAWDE chodzila w produkcji, bylo (20,30) — i tylko przez trzy dni.
# Para (30,44) do 1 wrzesnia nie istniala w kodzie ani razu: zyla wylacznie
# w opisach przy `browser.obserwuj_profil` i `run.py`, ktore przez caly ten
# czas mowily o widelkach, jakich stala nigdy nie miala.
#
# Wybor (30,44) zamiast (20,30) podnosi wolumen o okolo polowe, do ~1,2
# obserwacji na dobe. Ryzyko jest po stronie tempa, nie poprawnosci:
# obserwowanie ma potwierdzanie skutku, a profil juz obserwowany zapisuje
# sie jako `obserwacja_pominieta` i nie zjada slotu. Jesli tempo okaze sie
# za wysokie, obniz TU i nigdzie indziej.
#
# --- ODWROCONE TEGO SAMEGO DNIA, 1 WRZESNIA 2026, PO ZMIERZENIU SKUTKU -----
#
# Wpis wyzej stoi w calosci, bo opisuje, dlaczego obserwacje w ogole wrocily
# z zera — i to nadal jest prawda. Nieprawdziwe bylo to, po co je podnosilismy.
#
# UZASADNIENIE OBU STALYCH MOWILO O NASZYM KOSZCIE, NIE O SKUTKU. Przy
# `SUBSKRYPCJE_MIESIECZNIE` stalo doslownie „laduje w skrzynce wlasciciela,
# wiec waskie", a przy `FOLLOW_MIESIECZNIE` — „obserwacja nie przysyla nic
# mailem". Obie liczby byly wiec dobrane wedlug tego, co NAS mniej kosztuje,
# i wyszlo z tego trzy i pol raza wiecej dzialania w kanale, ktory dziala
# gorzej. To jest optymalizacja przeciw wlasnemu celowi.
#
# CZTERY POMIARY Z 1 WRZESNIA 2026, na ktorych stoja nowe liczby:
#
# 1. ODZEW WPROST. Cudzy eksperyment na 120 kontach: obserwacja -> 20% odzewu,
#    ale tylko 3,4% subskrypcji zwrotnych; subskrypcja -> 15% odzewu i 11,5%
#    subskrypcji. Ludzie odwdzieczaja sie DOSLOWNIE tym samym. To POSZLAKA
#    (jeden autor, nie dane platformy) i jedyna liczba tutaj, ktora nie jest
#    nasza — dlatego caly rachunek nizej jest podany tak, zeby dalo sie go
#    przeliczyc innym wspolczynnikiem.
# 2. NASZE WLASNE ZERO. Z 12 kont, ktorym dalismy subskrypcje, odwzajemnilo sie
#    ZERO. Mediana ich wielkosci ~5300 subskrybentow (skrajne 348 000
#    i 111 000) — celowalismy w duze i to jest osobna wada, ktora naprawia
#    kryterium doboru celu w `run.py`, a nie te widelki.
# 3. SKAD NAPRAWDE BIORA SIE CZYTELNICY. 11 z 19 naszych czytelnikow zostawilo
#    wczesniej slad interakcji z nami (wpisy `rodzaj="skutek"` w dzienniku:
#    199 rekordow, 69 roznych osob). 0 z 19 to konto, ktore MY zasubskrybowalismy.
# 4. ILE TE STALE DAJA NAPRAWDE. Nie „srodek widelek": przepuszczone przez
#    prawdziwe `stages.budzet_dnia` (`z_miesiaca` losuje ulamek dnia osobno,
#    a rozbieg scina gorna polowe widelek) przez 365 dni poza rozbiegiem
#    i 30 dni w rozbiegu.
#
#       stale        follow/mies  sub/mies  dzialan  oczekiwani subskrybenci
#       (30,44)+(6,12)     37,23      8,38     45,6  1,27 + 0,96 = 2,23
#       (10,16)+(12,20)    12,74     15,37     28,1  0,43 + 1,77 = 2,20
#       to samo, rozbieg    7,00     16,00     23,0  0,24 + 1,84 = 2,08
#
#    Czyli TEN SAM oczekiwany wynik (2,23 -> 2,20, roznica 1,3%) przy 38 procent
#    mniejszej liczbie dzialan na cudzych profilach. Sprawdzalem tez warianty
#    ostrzejsze — (8,12)+(16,24) daje 2,53 przy 29,2 dzialaniach — i ich NIE
#    biore: rachunek stoi na jednej poszlace z punktu 1, wiec nie ma podstaw
#    zeby na niej optymalizowac do drugiego miejsca po przecinku. Bierzemy
#    liczby, ktore przy tej samej pracy sa wyraznie ostrozniejsze.
#
# KOSZT, KTOREGO NIE ZNOSIMY I NIE UDAJEMY, ZE ZNOSIMY. Kazda subskrypcja to
# poczta w skrzynce wlasciciela, a nowe widelki podnosza ja z ~8 do ~15 maili
# miesiecznie z nowych zrodel. Sprawdzone 1 wrzesnia w calym `agent-v2`:
# NIE MA w kodzie zadnego ustawienia wyciszania powiadomien przy subskrybowaniu
# (`_klik_na_profilu` klika „Subscribe" i nic wiecej; jedyne „wycisz"
# w repozytorium to `CICHY_DZIEN_WYCISZA`, ktore dotyczy NASZEGO nadawania,
# oraz „Mute" w menu cudzego profilu, ktorego swiadomie nie tykamy). Nie
# dorabiam go tutaj — to zmiana w cudzym pliku i osobna decyzja. Do tego czasu
# to jest znany, przyjety koszt, a nie przeoczenie.
#
# CO MUSI ZAJSC, ZEBY TO ODWROCIC. Jesli po miesiacu `norma.py` pokaze, ze
# subskrypcje nadal daja zero nowych czytelnikow, to nie widelki sa wtedy zle,
# tylko DOBOR CELU — i poprawka idzie do `run.cele_wedlug_pierwszenstwa`,
# nie tutaj.
FOLLOW_MIESIECZNIE = (10, 16)      # 12,7/mies realnie; 0 z 19 czytelnikow stad
SUBSKRYPCJE_MIESIECZNIE = (12, 20)  # 15,4/mies realnie; 3,4x lepsza konwersja

# --- NIE JAK DRUGI BOT, 4.10.2026 (decyzja wlasciciela) --------------------
#
# Przeglad 4.10 porownal nas z drugim botem w TYM SAMYM WIEKU konta: oba zebraly
# prawie tyle samo ludzi, a naplyw, w ktorym nie brala udzialu zadna nasza
# obserwacja ani subskrypcja, byl u obu rowny (u nas ok. 8 osob tygodniowo).
# Przewaga drugiego bota to KANAL WYCHODZACY — wielokrotnie wiecej obserwacji
# i subskrypcji, z ktorych wraca kilka procent (u nas z 39 akcji wrocily 2 osoby;
# skutecznosc podobna, skala wielokrotnie mniejsza) — oraz szeroka pula celow do
# komentowania. Wlasciciel: „zmien tak, zeby NIE bylo jak najbardziej podobne".
#
# DZIENNE NADPISANIE MIESIECZNYCH WIDELEK. `None` = jak dotad (widelki
# miesieczne). Ustawione, idzie do `stages.budzet_dnia` jako STALA dobowa.
FOLLOW_DZIENNIE = 5
# 25.10.2026: 4 -> 1 (decyzja wlasciciela). Na obu kontach przyrost subskrybentow
# idzie za wyswietleniami, a nie za liczba naszych subskrypcji; subskrypcja zapycha
# skrzynke wlasciciela mailami cudzych publikacji. Obserwacje i komentarze zostaja.
# 16.11.2026: 1 -> 3 (wlasciciel: „nic nie odkladaj, wdrazaj”; analiza przyrostu: 8 z 37 zapisow drugiego
# konta to konta wczesniej przez nie zasubskrybowane, u nas 3 ze 138 odwzajemnionych subskrypcji).
SUBSKRYPCJE_DZIENNIE = 3

# SUFIT ODBIORCOW PRZY SUBSKRYPCJI. Subskrybujemy tylko publikacje, ktorych
# publicznosc (subskrybenci albo obserwujacy z publicznego profilu) nie
# przekracza tej liczby: dla konta z 350 tysiacami czytelnikow jestesmy szumem,
# a dla konta ze stoma — nowym nazwiskiem. Nieznany rozmiar to NIE dowod, ze
# konto jest male (`browser.konto_male`). `None` wylacza sito.
SUBSKRYPCJE_MAX_ODBIORCOW = 1000
# Ile kandydatow wolno OBEJRZEC w jednym przebiegu, szukajac malych kont. Sito
# jest tanie (publiczny JSON, bez przegladarki), ale duza czesc puli to konta
# wielkie — bez tego limitu blok zjadalby caly przebieg na odrzucanie.
SUBSKRYPCJE_MAKS_OGLADANYCH = 40

# SUFIT ODBIORCOW PRZY OBSERWACJI (6.10.2026, decyzja wlasciciela: „ok to wykonaj”).
# Do tego dnia obserwacja nie miala sita: od 4.10 cztery z szesciu obserwacji poszly
# do kont z 23-167 tys. obserwujacych, bo kandydaci z wyszukiwarki ida pierwsi i sa
# glownie duzi, a takie konta praktycznie nie odwzajemniaja (jedyna odwzajemniona
# obserwacja w `wzajemnosc.py` miala 11 obserwujacych). Prog luzniejszy niz przy
# subskrypcji (1000), bo obserwacja nie przysyla nikomu maili, a aktywny autor z kilkoma
# tysiacami czytelnikow nadal widzi, kto go obserwuje. `None` wylacza sito.
OBSERWACJE_MAX_ODBIORCOW = 5000
# Ile kandydatow wolno OBEJRZEC w jednym przebiegu przy obserwacji (jak przy subskrypcji).
OBSERWACJE_MAKS_OGLADANYCH = 40

# NOWI LUDZIE BEZ WCZESNIEJSZEGO KONTAKTU. Do 4.10 obserwowalismy i
# subskrybowalismy WYLACZNIE autorow, pod ktorymi juz komentowalismy („zbieranie
# nazwisk to nie budowanie kregu"). Pula takich ludzi to 173 hosty, z czego
# wiekszosc jest zbyt duza. Teraz na poczatek kolejki wchodza tez swiezi,
# trafni tematycznie autorzy z kanalu notek i z wyszukiwarki (`run.nowi_z_kanalu`):
# darmowy filtr tematyczny, bez wywolania modelu, bez wstrzykniec.
NOWI_BEZ_KONTAKTU = True

# KANAL NOTEK CZYTAMY STRONAMI. Jedna strona oddawala 1-4 notki do wyboru na
# przebieg, wiec sito z 1.10 (stare, ciche, ponad limit autora) nie mialo z czego
# wybierac. Kursor `nextCursor` daje kolejne strony; ta liczba to sufit stron.
STRONY_KANALU_NOTEK = 6

# RAMPA. Skok z ~1 do ~9 obserwacji i subskrypcji dziennie z dnia na dzien to
# nieciaglosc w zachowaniu konta, ktorej nie ma sensu ryzykowac dla tygodnia
# szybszego pomiaru. Trzy stopnie do poziomu docelowego; stopien obowiazuje od
# podanego dnia UTC wlacznie; dzien PRZED pierwszym idzie na pierwszym stopniu, a
# PO ostatnim zostaje ostatni (poziom docelowy = stale wyzej). (od, follow, subskrypcje, komentarze)
RAMPA_AKTYWNOSCI = (
    ("2026-10-04", 3, 2, (10, 13)),
    ("2026-10-07", 4, 3, (12, 16)),
    ("2026-10-10", 5, 4, (14, 20)),
    ("2026-10-25", 5, 1, (14, 20)),   # subskrypcje 4 -> 1 (decyzja wlasciciela 25.10.2026)
    ("2026-11-17", 5, 3, (14, 20)),   # subskrypcje 1 -> 3 (wlasciciel 16.11.2026: „nic nie odkladaj”)
)


def rampa_aktywnosci(dzien: str):
    """Stopien rampy na dany dzien (`YYYY-MM-DD`): `(follow, subskrypcje, widelki komentarzy)`.

    Przed pierwszym stopniem zwraca PIERWSZY (najostrozniejszy), a nie poziom
    docelowy: stale dzienne w tym pliku to poziom DOCELOWY, wiec dzien sprzed
    rampy wpadalby od razu na pelne wolumeny. Po ostatnim stopniu zwraca ten
    ostatni, wiec rampa nie wymaga sprzatania po sobie. `None` tylko przy pustej
    tabeli — wtedy obowiazuja stale dzienne i widelki z konfiguracji.
    """
    if not RAMPA_AKTYWNOSCI:
        return None
    wybrany = RAMPA_AKTYWNOSCI[0][1:]
    for od, follow, subskrypcje, komentarze in RAMPA_AKTYWNOSCI:
        if str(dzien) >= od:
            wybrany = (follow, subskrypcje, komentarze)
    return wybrany


def normy_dzienne() -> dict[str, float]:
    """Ile czego POWINNO wychodzic dziennie — srodek widelek.

    Liczone z tych samych stalych, ktore rozdzielaja budzet, zeby nie powstala
    druga lista liczb do rozjechania. Klucze sa takie, jak `rodzaj` w dzienniku
    dzialan — inaczej licznik porownywalby normy z niczym.

    PO CO. Przez osiem dni agent wystawil 23 notki przy normie 5 dziennie,
    czyli 58 procent, komentarzy 55, restackow 33 — i nikt tego nie wiedzial,
    bo nikt nie liczyl. Licznik `zrobione` zyl w pamieci jednego przebiegu,
    drukowal sie na koncu i ginal. Norma bez pomiaru jest zyczeniem.
    """
    return {
        "notka": float(len(NOTE_MIX_OTHER_DAY)),
        "polubienie": sum(LAJKI_DZIENNIE) / 2,
        "komentarz": sum(KOMENTARZE_DZIENNIE) / 2,
        "restack": sum(RESTACK_DZIENNIE) / 2,
        "subskrypcja": (float(SUBSKRYPCJE_DZIENNIE) if SUBSKRYPCJE_DZIENNIE is not None
                        else sum(SUBSKRYPCJE_MIESIECZNIE) / 2 / 30),
        # NAZWA MUSI BYC TAKA, JAK `rodzaj` W DZIENNIKU. Bylo tu "follow",
        # a `browser.obserwuj_profil` zapisuje "obserwacja" — licznik
        # porownywal wiec norme z niczym i zglaszal 0% przy dzialajacym
        # bloku. Dokladnie ta klasa bledu, ktora ten licznik ma lapac.
        "obserwacja": (float(FOLLOW_DZIENNIE) if FOLLOW_DZIENNIE is not None
                       else sum(FOLLOW_MIESIECZNIE) / 2 / 30),
    }


# Ponizej ilu procent normy uznajemy, ze cos jest zepsute, a nie po prostu
# chudsze. Prog jest niski celowo: budzety sa LOSOWANE z widelek i dzielone
# na przebiegi, wiec wahania rzedu kilkunastu procent to normalna praca.
# Polowa normy utrzymujaca sie przez tydzien to juz nie wahanie.
PROG_ALARMU_WOLUMENU = 60
# ODBLOKOWANE decyzja wlasciciela 2026-08-19. Restack cudzej notki z wlasnym
# zdaniem trafia do kanalu NASZYCH obserwujacych, powiadamia autora oryginalu
# i stawia nasze zdanie obok jego — za cene jednego zdania, nie calej notki.
#
# Wask0 celowo. Restack jest publicznym aktem na cudzej tresci: przy dziesieciu
# dziennie konto wyglada jak wzmacniacz, a nie jak ktos, kto czyta. Jeden-dwa
# to tyle, ile czlowiek naprawde uzna za warte podania dalej.
# --- ciche dni ---------------------------------------------------------------
# Publikacja nadajaca identycznie codziennie czyta sie jak kanal, a nie jak
# ktos, kto mysli. To byl ostatni wyrazny podpis automatu na tym profilu:
# siedem dni z rzedu, ten sam rytm, zadnej przerwy.
#
# Ale cichy dzien wycisza NADAWANIE, nigdy ODPOWIADANIE. Nieodpisanie komus,
# kto sie do nas odezwal, nie jest cisza tylko lekcewazeniem — i akurat to
# widac natychmiast.
#
# Decyzja musi byc TA SAMA dla wszystkich przebiegow tego samego dnia. Losowanie
# per przebieg dalo by dzien, w ktorym rano jest cicho, a wieczorem nie — czyli
# gorzej niz brak ciszy. Dlatego liczymy ja z daty, deterministycznie.
CICHY_DZIEN_NA_ILE = 8          # srednio jeden na osiem dni
CICHE_DNI_WLACZONE = True

# CO WYCISZA CICHY DZIEN — jedna lista, dwoch czytelnikow.
#
# `run.py` zeruje przydzial na te pozycje; `norma.py` nie wlicza takich dni do
# sredniej. Bez wspolnej listy te dwa miejsca sie rozjezdzaja i licznik krzyczy
# „0/5, ponizej progu" w dniu, w ktorym system zachowal sie dokladnie tak, jak
# zaprojektowano. Alarm, ktory myli sie regularnie, uczy ignorowania siebie.
#
# WYCISZAMY TO, CO NADAJEMY. Komentarze, polubienia i odpowiedzi zostaja, bo to
# czytanie cudzych rzeczy — a nieodpisanie komus, kto sie odezwal, nie jest
# cisza, tylko lekcewazeniem.
#
# RESTACKI WYSZLY Z LISTY 19.10.2026 (decyzja wlasciciela po porownaniu z drugim
# kontem). Na 21 dob cztery byly ciche i w kazda z nich wyswietlenia spadaly do
# kilkunastu, a restack jest u nas najwiekszym zrodlem zapisow przypisanych
# tresciom (5 z 14 w panelu Substacka). Rytm WLASNYCH notek, przed
# ktorym ta cisza miala bronic, zostaje — przekazanie dalej cudzej notki to
# czytanie, nie nadawanie. Pelne wylaczenie: `CICHE_DNI_WLACZONE = False`.
# Wplyw na E12: tygodnie od 20.10 dostaja restacki takze w dzien ciszy, w normie
# swojego ramienia — patrz `docs/POMIAR_I_EKSPERYMENTY_2026-09-27.md`.
#
# Dwie nazwy tej samej rzeczy, bo budzet mowi w liczbie mnogiej, a dziennik w
# pojedynczej. Zgodnosc obu krotek pilnuje test.
CICHY_DZIEN_WYCISZA = ("notki",)

# NAZWA W BUDZECIE -> NAZWA W DZIENNIKU. Dwie konwencje istnieja naprawde:
# budzet mowi „ile czego dzis wolno" (liczba mnoga), dziennik notuje pojedyncze
# zdarzenia (liczba pojedyncza). Dopoki to tlumaczenie siedzialo w glowie, dwa
# miejsca w kodzie mialy wlasne kopie i jedno z nich sie rozjechalo — licznik
# porownywal norme „follow" z dziennikiem, ktory zapisuje „obserwacja", i
# meldowal 0% przy dzialajacym bloku.
BUDZET_NA_RODZAJ = {
    "notki": "notka",
    "komentarze": "komentarz",
    "lajki": "polubienie",
    "restacki": "restack",
    "subskrypcje": "subskrypcja",
    "follow": "obserwacja",
}

# Wyprowadzone, NIE przepisane recznie — zeby nie dalo sie rozjechac.
CICHY_DZIEN_WYCISZA_RODZAJE = tuple(BUDZET_NA_RODZAJ[k]
                                    for k in CICHY_DZIEN_WYCISZA)


def _cisza_z_hasza(dzien: str) -> bool:
    import hashlib

    liczba = int(hashlib.sha256(("%s|cisza" % dzien).encode("utf-8")).hexdigest()[:8], 16)
    return liczba % CICHY_DZIEN_NA_ILE == 0


def cichy_dzien(kiedy=None) -> bool:
    """Czy dzis nie nadajemy. Ta sama odpowiedz przez caly dzien.

    Sam hasz daje SKUPISKA: na dwoch latach wypadly cztery ciche dni z rzedu,
    a to juz nie jest przerwa na myslenie, tylko porzucone konto. Wiec dzien
    jest cichy tylko wtedy, gdy poprzedni nie byl — deterministycznie, bez
    zadnego stanu do zapamietania, i nadal identycznie dla wszystkich
    przebiegow tej samej doby.
    """
    from datetime import datetime, timedelta, timezone

    if not CICHE_DNI_WLACZONE or CICHY_DZIEN_NA_ILE < 2:
        return False
    kiedy = kiedy or datetime.now(timezone.utc)
    dzis = kiedy.strftime("%Y-%m-%d")
    wczoraj = (kiedy - timedelta(days=1)).strftime("%Y-%m-%d")
    return _cisza_z_hasza(dzis) and not _cisza_z_hasza(wczoraj)


# Zjechane z 2-4 na 1-2 (2026-08-20). Restack stawia NASZE nazwisko obok
# cudzego tekstu — to najmocniejszy gest w calym repertuarze i jedyny, ktory
# firmuje czyjes zdanie. Cztery dziennie to nie czytanie, tylko rozdawanie
# poparcia. Zmierzone wykonanie i tak wynosilo 0,4 dziennie.
# 13.11.2026: 3-4 (wlasciciel: „ok to zrob te zmiany"). E12 (6 tygodni ABBAAB, 29.09-9.11): ramie
# 3-5 dziennie dalo +0,57 subskrybenta na dobe wobec +0,33 przy 1-3 i wiecej odwiedzin profilu
# (1,05 wobec 0,81) — kierunek, nie dowod; NIA robi ok. 4 dziennie, a restacki sa jej glownym
# zrodlem zapisow (18 z 35). Gorna granica 4 zostaje (`tests/test_restack.py`).
RESTACK_DZIENNIE = (3, 4)

# Dopisek do cudzej notki. Powyzej tego to juz nie dopisek, tylko wlasna notka
# doczepiona do czyjegos tekstu — a wtedy lepiej napisac wlasna notke.
RESTACK_MAX_SLOW = 40
# E24, ramie „on" (`prompts/restack_glos.md`): polecenie prosi o 60 slow w trzech zdaniach, limit stoi wyzej,
# bo model przekracza prosbe o kilka slow, a odrzucony restack to stracone miejsce w dobie.
RESTACK_MAX_SLOW_GLOS = 75

# Pierwszy miesiac na dolnej polowie widelek. Nowe konto z jednym artykulem,
# ktore nagle obserwuje dwadziescia osob, wyglada dokladnie jak farma.
# Ile razy dziennie odpala sie agent. Dzienny przydzial dzieli sie na tyle
# przebiegow, zeby notki rozkladaly sie na GODZINY, a nie wychodzily jedna po
# drugiej w odstepie trzech minut — to wlasciciel zauwazyl na profilu.
# PIEC OD 30 sierpnia 2026, bylo trzy. Nie dlatego, ze agent ma robic wiecej
# rzeczy na raz, tylko dlatego, ze normy nie mialy gdzie sie zmiescic w czasie.
# Policzone: 19 komentarzy przy odstepie srednio 10 min to 236 min samego
# czekania, notki potrzebuja kolejnych ~190. Razem 426 min przy pojemnosci
# 3 x 150 = 450 — zero zapasu, wiec pierwsze potkniecie zabieralo norme.
# Przy pieciu przebiegach na przebieg przypadaja 4 komentarze i 1 notka, co
# miesci sie z zapasem.
PRZEBIEGOW_DZIENNIE = 5

# ILE CZASU MA PRZEBIEG. Musi zgadzac sie z `TimeoutStartSec` w pliku uslugi —
# to jedyne miejsce, gdzie ta sama liczba stoi dwa razy, i pilnuje tego test,
# bo rozjazd wychodzilby dopiero przy realnym przebiegu.
#
# 16 sierpnia systemd ubil przebieg po 2,5 h, bo mial do wystawienia szesnascie
# komentarzy przy odstepach 3-8 minut. Zabity SIGTERM-em proces nic nie zapisal,
# wiec wiersz wisial w bazie jako RUNNING do najblizszej kontroli zdrowia.
# Agent ma teraz konczyc SAM, zanim zegar go zetnie w polowie zdania.
# ILE RAZY PROBUJEMY WYSTAWIC GOTOWY ARTYKUL W JEDNYM PRZEBIEGU.
#
# ZMIERZONE 2 wrzesnia 2026 na odtworzeniu: przebieg z UDANA publikacja
# i przebieg z NIEUDANA zapisywaly sie w bazie IDENTYCZNIE — `DONE`, notatka
# pusta — a trzy nieudane z rzedu nie budzily alarmu ani razu. `wystaw_artykul`
# lapie kazdy wyjatek u siebie i oddaje slownik, a `_napisz_i_zapisz` konczylo
# BEZWARUNKOWYM `return 0`.
#
# Tekst jest juz napisany i oplacony (1,4-2,1 USD), a ponowienie kosztuje jedno
# wejscie przegladarka i ZERO dolarow. Podwojnej publikacji nie ma jak zrobic:
# `wystaw_artykul` zaczyna od `potwierdz_artykul` i przy tekscie, ktory jednak
# wyszedl, oddaje `pominiete=True`.
PROB_PUBLIKACJI_ARTYKULU = 3
PRZERWA_MIEDZY_PROBAMI_ARTYKULU_S = 120

# ILE RAZY RUTYNA DNIA PROBUJE DOWIEZC ZALEGLY ARTYKUL, zanim przestanie.
# Piec przebiegow dziennie razy dwanascie prob to dwa i pol dnia dobijania sie.
# TO NIE JEST BRAMKA: tekst zostaje na dysku, znacznik zostaje, alarm krzyczy.
# To jest tylko koniec petli, ktora dowiodla, ze nie dziala.
PROB_ZALEGLEGO_ARTYKULU = 12

# SKROCONE Z 9000 NA 6900 (2,5 h -> 1 h 55 min), 3 wrzesnia 2026.
#
# PRZEBIEG ZJADAL NASTEPNY PRZEBIEG. Najkrotszy odstep miedzy terminami zegara
# to 2 h 10 min (19:20 -> 21:30 i 21:30 -> 23:40), a `RandomizedDelaySec`
# przesuwa start o kolejne minuty — wiec skuteczna luka byla 105 min przy
# limicie 150. Przebieg, ktory trwal dluzej, TRZYMAL ZAMEK w chwili, gdy
# odpalal sie nastepny, i nastepny konczyl sie po cichu bez zadnej pracy.
#
# ZMIERZONE na 54 przebiegach od 20 sierpnia do 3 wrzesnia 2026:
#     mediana 70 min, srednia 76 min
#     14 z 54 (26 procent) trwalo dluzej niz 130 min — czyli dluzej niz odstep
#     3 z 54 zostaly ZABITE przez systemd dokladnie po 150,0 min (status FAILED)
# Co czwarty przebieg mogl wiec skasowac swojego nastepce, a trzy zostaly
# przeciete w polowie zdania.
#
# Dobor liczby: 6900 < 7200, gdzie 7200 to najkrotszy odstep (7800 s) minus
# nowy poslizg (600 s). Zapas piec minut. Razem z tym idzie
# `RandomizedDelaySec=600` w pliku zegara — przy 1500 nawet 6900 sie nie
# miescilo. Test `test_jednostki_systemd` liczy to teraz sam z pliku zegara,
# zeby rozjazd nie czekal na kolejna noc.
LIMIT_CZASU_PRZEBIEGU_S = 6900
# Zapas na domkniecie: ostatnia publikacja, zamkniecie przebiegu, alarm.
ZAPAS_CZASU_S = 900

# Jaka czesc tematow skauta ma wychodzic z kanalow, ktore konto obserwuje.
#
# Decyzja wlasciciela z 30 sierpnia, po pomiarze: przed nia z kanalow
# pochodzilo PIEC tematow na dwadziescia (25%), a pozostale pietnascie z pamieci
# modelu. Pamiec dala niemal wylacznie historie sadowe — wszystkie osiem tematow
# artykulowych bylo pozwem, nakazem regulatora albo ugoda, ani jeden nie mowil o
# tym, co maszyna robi.
#
# Kanaly sa jedynym zrodlem, ktore mowi o RZECZY SAMEJ: modelach, ukladach,
# oknach kontekstu, benchmarkach, cenach. Kwota naprawia wiec dwie rzeczy naraz
# — aktualnosc i to, ze konto o AI przestalo pisac o AI.
#
# PROG, NIE OBCIECIE. Ponizej progu mowimy glosno w logu i ustawiamy zakotwiczone
# na czele kolejki, ale nie kasujemy reszty: tydzien, w ktorym kanaly mowia samymi
# naglowkami, jest mozliwy i nie jest wina skauta.
SKAUT_UDZIAL_Z_KANALOW = 0.75

ROZBIEG_DNI = 30

# Odstepy miedzy dzialaniami, w sekundach. Pietnascie polubien w dziewiecdziesiat
# sekund to nie jest czytanie i kazdy system to widzi.
# Odstepy ROZNE dla roznych czynnosci, bo czlowiekowi roznie dlugo zajmuja.
# Jeden wspolny odstep 45-180 s dawal notke po notce w trzy minuty — a nikt tak
# nie publikuje. Polubienie co minute jest za to zupelnie naturalne.
#
# W sekundach, losowane w tych granicach osobno przy kazdym dzialaniu.
ODSTEPY = {
    # 45-90 MIN, nie 10-25. Zmierzone na profilu: notki wychodzily PARAMI
    # kilkanascie minut po sobie, potem cisza na trzy i pol godziny, i tak trzy
    # razy dziennie. To nie byl rytm czlowieka, tylko ksztalt PRZEBIEGU widoczny
    # na osi czasu: zegar budzil agenta, ten robil swoje dwie notki jedna po
    # drugiej i zasypial. Nikt nie musial analizowac stylu — wystarczylo
    # spojrzec na profil.
    #
    # Gorna granica jest przycieta do przebiegu: dwie notki po 90 minut mieszcza
    # sie w limicie czasu, trzy juz nie — i wtedy `zostal_czas` uczciwie konczy
    # dzien krocej, zamiast dac sie przeciac w polowie.
    # PRZYCIETE 30 sierpnia 2026 po policzeniu, dlaczego norma notek stala na
    # 57 procent przez pietnascie dni. Arytmetyka byla bezlitosna: budzet na
    # notki w przebiegu to 81 min, dwie notki przy odstepie 68 min potrzebuja
    # 76 min — a zwloka przed pierwsza notka zjadala srednio kolejne 20 min,
    # o czym planista nie wiedzial. 76 + 20 = 96 min przy budzecie 81, wiec
    # druga notka NIE MIALA PRAWA sie zmiescic. Trzy przebiegi po jednej notce
    # to 3 dziennie; zmierzona srednia wynosila 2,9.
    #
    # 35-65 min zamiast 45-90: dwie notki potrzebuja teraz 58 min i mieszcza sie
    # z zapasem, a rytm nadal nie jest rytmem maszyny — pol godziny do godziny
    # przerwy miedzy notkami czyta sie jak czlowiek wracajacy do tematu.
    # ZOSTAJE 35-65 MIN, mimo skrocenia przebiegu do 6900 s (3 wrzesnia 2026).
    #
    # Skracalem to na chwile do 30-50 min, zeby dwie notki mieszcily sie w
    # krotszym przebiegu, i `test_rytm` sluszznie oblal: gorna granica jest tym,
    # co odroznia rytm czlowieka od rytmu maszyny. Przerwy zawsze miedzy 30 a 50
    # minut sa REGULARNIEJSZE niz 35-65, a regularnosc jest wlasnie podpisem,
    # ktory chcemy ukryc.
    #
    # Czas na druga notke kupiony wiec UDZIALEM, nie skracaniem przerwy:
    # `UDZIAL_CZASU_NA_NOTKI` z 0,60 na 0,75. Uzasadnienie jest pomiarowe, nie
    # wygodowe — 3 wrzesnia zmierzone po rownym czasie (24 h): notka ma mediane
    # 23 wyswietlen, komentarz 0, wiec czas przebiegu nalezy do notek.
    #
    # Rachunek dla NAJGORSZEGO losowania: 2 x 240 + 3900 = 4380 s przy budzecie
    # 0,75 x 6000 = 4500 s. Dwie notki na przebieg sa gwarantowane, nie
    # prawdopodobne — takze wtedy, gdy wypadnie 65 minut.
    "notka":      (2100, 3900),  # 35-65 min
    # CO NAJMNIEJ PIEC MINUT — decyzja wlasciciela z 30 sierpnia: „zeby nie
    # wygladal jak bot nakurwiajacy 10 komentarzy w 10 sekund". Dolna granica
    # byla 3 min i to za malo: przy serii komentarzy trzyminutowe odstepy widac
    # na osi czasu tak samo dobrze, jak sekundowe.
    "komentarz":  (300, 900),    #  5-15 min: przeczytac cudzy tekst i odpowiedziec
    # WYDLUZONE Z 2-7 NA 5-15 MIN, 30 sierpnia 2026 — z pomiaru, nie z ostroznosci.
    #
    # Odpowiedzi i komentarze pod NOTKAMI ida ta sama sciezka (`wystaw_odpowiedz`),
    # i to ona sie psula: komentarz pod postem przepadal w 7 procentach, pod notka
    # w 30, odpowiedz pod notka w 15. Rozbite na pozycje w serii wyszlo tak:
    #
    #     pierwsza akcja  39 prob   4 porazki   10%
    #     druga           16        5           31%
    #     trzecia          8        2           25%
    #     czwarta          4        2           50%
    #
    # Awaryjnosc potraja sie PO PIERWSZEJ AKCJI, przy odstepie srednio czterech
    # minut. Cel nie ma z tym nic wspolnego — to samo tempo. Sprawdzone osobno:
    # 0 z 7 zgubionych odpowiedzi wyladowalo gdziekolwiek na naszym profilu, wiec
    # nie chodzi o klikniecie w zly element, tylko o to, ze wysylka nie przechodzi.
    #
    # PROBKI SA MALE (16, 8, 4) i to trzeba pamietac: kierunek jest wyrazny,
    # dokladne liczby nie. Wracamy do pomiaru po tygodniu na nowym odstepie.
    "odpowiedz":  (300, 900),    #  5-15 min
    "lajk":       (30, 90),      # 0,5-1,5 min: przewijanie kanalu
    # Restack wymaga PRZECZYTANIA cudzej notki i napisania wlasnego zdania.
    # Kilkanascie sekund miedzy jednym a drugim znaczyloby, ze nie czytalismy
    # zadnej — a to widac na profilu tak samo, jak widac bylo notki parami.
    "restack":    (600, 1800),   # 10-30 min
}
ODSTEP_MIEDZY_DZIALANIAMI = (45, 180)   # zapas dla czynnosci bez wlasnego wpisu

# ZWLOKA PRZED PIERWSZA NOTKA PRZEBIEGU. Bez niej pierwsza notka wychodzila
# zawsze kilka minut po starcie zegara, wiec piec razy dziennie o tej samej
# porze co do kwadransa. Losowa zwloka rozmywa sam moment startu — godziny
# zostaja te, ktore wybralismy, ale minuty przestaja byc przewidywalne.
# PRZYCIETE 30 sierpnia 2026 z (0, 2400). Zwloka jest OZDOBNA — rozmywa moment
# startu — ale wydawana byla z tego samego budzetu, co notki, i planista o niej
# nie wiedzial: `zmiesci_sie` liczylo miejsce na dwie notki PRZED odespaniem
# sredniego kwadransa. Przy budzecie 81 min i dwoch notkach za 58 min zapas
# wynosi 23 min, wiec zwloka do 15 min go nie zjada, a nadal robi swoje.
ZWLOKA_PRZED_NOTKAMI = (0, 900)         # 0-15 min

# ILE CZASU PRZEBIEGU WOLNO ZJESC SAMYM NOTKOM.
#
# Rozdzielnik dzienny nie wiedzial nic o czasie: dzielil norme tak, jakby
# dzialania byly natychmiastowe. Po wydluzeniu odstepow do 45-90 minut wieczorna
# rutyna dostala CZTERY notki, czyli od trzech do szesciu godzin samego czekania
# przy budzecie dwoch godzin pietnastu minut. Po 2h17 miala jedna notke i spala,
# a do czternastu zaplanowanych komentarzy nie doszla wcale.
#
# Notki maja pierwszenstwo, bo sa rzadsze i wazniejsze — ale nie caly przebieg.
# PODNIESIONE Z 0,60 NA 0,75 — 3 wrzesnia 2026, razem ze skroceniem przebiegu.
#
# Przebieg ma teraz 6900 s zamiast 9000 (patrz `LIMIT_CZASU_PRZEBIEGU_S`), bo
# dluzszy zjadal swojego nastepce. Przy 0,60 druga notka nie mieszcila sie w
# najgorszym losowaniu przerwy i przebieg oddawal jedna — cicho, bez bledu.
#
# Wybor jest miedzy „mniej notek" i „mniej czasu na komentarze". Rozstrzyga
# pomiar z 3 wrzesnia, po rownym czasie 24 h od pierwszego pomiaru:
#     notka      52 dojrzale   mediana 23 wyswietlen   2,94 polubien/szt
#     komentarz  37 dojrzalych mediana  0 wyswietlen   0,27 polubien/szt
# Czas przebiegu nalezy wiec do notek. Komentarzom zostaje 0,25 budzetu, co
# przy przerwie 5-15 min miesci dwa na przebieg, czyli dziesiec na dobe przy
# planie osmiu.
UDZIAL_CZASU_NA_NOTKI = 0.75

# NADRABIANIE PO STRACONYM PRZEBIEGU — dwie stale, ktore wlaczaja sie SAME
# i tylko wtedy, gdy doba jest w plecy.
#
# PO CO. Sufit dwoch notek na przebieg jest CZASOWY, nie budzetowy: przy
# pieciu przebiegach daje dokladnie dziesiec notek, czyli plan co do jednej i
# zero zapasu. Stracony przebieg zabieral wiec dwie notki NA STALE — dodatkowy
# przydzial nic nie dawal, bo przycinal go czas, a nie budzet. Doba konczyla
# sie na osmiu i zaden licznik nie mowil, ze to porazka, bo „przydzial
# wykonany".
#
# JAK. Gdy do konca doby zostaje wiecej notek, niz zmiesci sie po dwie na
# przebieg, ten przebieg dostaje wiekszy udzial czasu i KROTSZA przerwe miedzy
# notkami — i bierze trzy. Policzone: 720 + 2 x 2400 = 5520 s przy budzecie
# 0,95 x 6000 = 5700 s. Cztery notki nadal sie nie mieszcza i to jest celowe.
#
# CZEGO TO NIE ROBI. Nie przyspiesza doby, w ktorej wszystko idzie dobrze —
# przy dwoch na przebieg warunek nie jest spelniony ani razu, wiec zwykly
# rytm 30-50 min zostaje nietkniety. Krotsza przerwa wchodzi WYLACZNIE po
# stracie, i to jest wybor swiadomy: 30 minut miedzy notkami zamiast 40 jest
# mniej ludzkie niz zwykle, ale brak notki jest jeszcze mniej ludzki.
UDZIAL_CZASU_NA_NOTKI_NADRABIANIE = 0.95
# 35-40 MIN, czyli WEWNATRZ zwyklego zakresu 35-65. To wazne: nadrabianie nie
# wprowadza tempa, ktorego normalnie nie ma — wybiera tylko krotszy koniec
# tego, co i tak sie zdarza. Podpisu maszyny z tego nie bedzie.
#
# Rachunek: 3 x 240 + 2 x 2400 = 5520 s przy budzecie 0,95 x 6000 = 5700 s.
# Czwarta notka nadal sie nie miesci i to jest celowe.
ODSTEP_NOTKI_NADRABIANIE = (2100, 2400)   # 35-40 min

# Ile trwa samo dzialanie poza przerwa: napisanie, sprawdzenie faktow,
# wystawienie i potwierdzenie u zrodla. Z realnych przebiegow.
CZAS_DZIALANIA_S = 240
# USUNIETE 2026-08-20: MAX_DZIALAN_NA_GODZINE = 12 nie bylo egzekwowane nigdzie.
# Tempo wyznaczaja ODSTEPY miedzy dzialaniami i nic poza nimi. Nie dopisuje
# limitu godzinowego przy okazji audytu — nowy, nieprzetestowany ogranicznik
# w srodku przegladu to gorszy pomysl niz uczciwe przyznanie, ze go nie ma.

# USUNIETE 2026-08-20: MAX_KOMENTARZY_NA_PUBLIKACJE = 2 nie bylo egzekwowane
# przez ZADNA linie kodu. Sam powolalem sie na nie tego samego dnia jako na
# istniejace zabezpieczenie — i to jest cala szkoda, jaka robi martwa stala:
# czyta sie ja jak gwarancje, ktorej nie ma.
#
# Zabezpieczenie istnieje i jest OSTRZEJSZE: `_za_niedawno_u_nich` w kanal.py
# odsiewa publikacje, u ktorych komentowalismy w ostatnich
# ODSTEP_DNI_NA_PUBLIKACJE dniach — czyli raz na cztery dni, nie dwa razy
# dziennie.

# NIE KOMENTUJEMY SWIEZYCH POSTOW. Wlasciciel opisal to najlepiej: napisal notke
# i piec sekund pozniej ktos odpisal ogolnikowa zgoda — i to zdradza bota
# natychmiast, zanim ktokolwiek przeczyta tresc odpowiedzi. Czlowiek najpierw
# musi tekst ZOBACZYC i PRZECZYTAC.
#
# Losujemy prog dla kazdego posta osobno, w minutach.
MIN_WIEK_POSTA_MIN = (90, 900)      # od poltorej godziny do pietnastu

# NOTKA TO NIE ARTYKUL i zyje godziny, nie dni. Ten sam prog co dla artykulow
# oznaczal, ze pod notki wchodzilismy zawsze PO koncu rozmowy: przeglad pokazal
# dwa cele na przebieg, oba z zerem odpowiedzi, i trzy odrzucone jako za swieze.
# Nadal czekamy — bo odpowiedz piec sekund po notce zdradza automat, i to
# wlasciciel zauwazyl pierwszy — ale tyle, ile trwa przeczytanie, nie pol dnia.
MIN_WIEK_NOTKI_MIN = (20, 90)       # od dwudziestu minut do poltorej godziny

# ILU KOMENTARZY POD CELEM JESZCZE NIE UWAZAMY ZA TLOK. Wyszukiwarka oddawala
# posty ze srednio 45 komentarzami, jeden ze 126 — a komentarz sto dwudziesty
# siodmy jest niewidoczny. Swieze konto nie wygrywa glosnoscia, tylko byciem
# wczesnie tam, gdzie rozmowa dopiero sie zaczyna.
KOMFORTOWO_KOMENTARZY = 25

# Ile dni odstepu przed kolejnym komentarzem pod TA SAMA publikacja. Komentarz
# pod kazdym kolejnym tekstem tej samej osoby to drugi najczytelniejszy sygnal
# automatu — czlowiek nie czyta wszystkiego, co ktos wypuszcza.
ODSTEP_DNI_NA_PUBLIKACJE = 4

# NAJSTARSZY CEL KOMENTARZA (1.10.2026, decyzja wlasciciela). `MIN_WIEK_*` pilnuje
# tylko, zeby nie wejsc za szybko; gornej granicy nie bylo, a wyszukiwarka
# Substacka oddaje teksty trafne, nie swieze. Zmierzone 28.09-1.10: z 12
# komentarzy pod artykulami 7 trafilo pod teksty starsze niz 2 miesiace
# (najstarszy 1,5 roku; 27.09 nawet 2,6 roku), 2 pod mlodsze niz doba — tam,
# gdzie nikt juz nie czyta. Nieznana data liczy sie jako stara.
# Notki: 48 h od 1.10, 36 h od 4.10 — notka zyje godziny, a pod swiezym zywym
# watkiem (<= 12 h) komentarz ma kilka razy wiecej wyswietlen niz pod
# dobowym, dlatego drugi bot tez ucina po 36 h.
#
# 28.10.2026 (analiza komentarzy, `docs/KOMENTARZE_STYL_I_ROZMOWA_2026-10-28.md`):
# artykuly 7 -> 3 dni, notki 36 -> 24 h. Pod artykulami starszymi niz 72 h nie mielismy
# ANI JEDNEGO komentarza z >= 2 polubieniami lub odpowiedzia postronnego (0 na 163; przy
# <= 72 h: 12%; „jakakolwiek reakcja" bywa i tam: 19%); u rowiesnikow komentarz
# starszy niz 3 doby traci ok. 41 pkt proc. szansy na polubienie. Notki starsze
# niz 2 doby: -24 pkt proc. (N=42). NIE schodzimy do okna „notka <= 6 h": w naszych
# danych takie notki maja 33-38% polubien wobec ok. 51% przy 6-24 h (p = 0,02).
MAKS_WIEK_POSTA_DO_KOMENTARZA_DNI = 3
MAKS_WIEK_NOTKI_DO_KOMENTARZA_H = 24

# CZY AUTOR ODPOWIADA KOMENTUJACYM (28.10.2026) — glowne kryterium kolejnosci celow.
# Najsilniejsza i najtrwalsza cecha celu w analizie komentarzy: autor, ktory nikomu
# nie odpisuje, odpowiada nam w ok. 3% przypadkow, a taki, ktory odpisuje wiekszosci
# komentujacych — w ok. 50% (artykuly), ok. polowa naszych komentarzy trafiala do tych
# pierwszych. Ocena z JEGO wczesniejszych watkow (`odpowiadalnosc.py`), bez naszych
# komentarzy i bez kont siostrzanych. Autor o niskim wyniku ZEJDZIE NA KONIEC kolejki
# (nie jest wykluczany); `ODPOWIADALNOSC_PROBA_BEZ_FILTRA` celow idzie bez kary, zeby
# nie zamknac sie w kilku responsywnych kontach (petla wzajemnych polubien).
ODPOWIADALNOSC_WLACZONA = True
ODPOWIADALNOSC_NISKA = 0.05              # <= tyle komentarzy z odpowiedzia autora = „niska"
ODPOWIADALNOSC_MIN_KOMENTARZY_ARTYKUL = 4   # tyle cudzych komentarzy 1. poziomu trzeba zobaczyc
ODPOWIADALNOSC_MIN_KOMENTARZY_NOTKA = 2
ODPOWIADALNOSC_POSTY = 3                  # ile ostatnich wpisow autora czytamy
ODPOWIADALNOSC_TTL_DNI = 5                # wynik autora (artykuly) wazny tyle dni
ODPOWIADALNOSC_TTL_NOTKI_H = 12           # wynik z watku notki wazny tyle godzin
ODPOWIADALNOSC_BLAD_TTL_H = 24            # nieudane zapytanie nie jest powtarzane przez tyle godzin
ODPOWIADALNOSC_MAKS_ZAPYTAN = 20          # nowych sprawdzen w jednym wywolaniu (reszta = nieznana)
ODPOWIADALNOSC_MAKS_SEKUND = 90           # twardy sufit czasu na jedno wywolanie
# Liczymy tylko komentarze, ktore mialy czas na odpowiedz autora. Bez tego swiezy watek (autor jeszcze nie
# zajrzal) wygladalby jak autor, ktory nie odpisuje: na probce 377 watkow notek 44% klas „niska" z pierwszej
# godziny bylo w pelnym watku „ok" (przeglad 28.10). Komentarz bez daty liczy sie jako dojrzaly.
ODPOWIADALNOSC_MIN_WIEK_KOMENTARZA_H = 6
# Numer uzytkownika naszego konta na Substacku (komentarze w watkach notek nie niosa uchwytu, tylko `user_id`);
# razem z `KONTA_SIOSTRZANE` nie liczymy ich jako „cudzych".
KONTO_WLASNE_UID = frozenset(
    int(x) for x in _env("KONTO_WLASNE_UID", "528224862").replace(";", ",").split(",")
    if x.strip().isdigit())
ODPOWIADALNOSC_PROBA_BEZ_FILTRA = 0.25    # udzial celow o niskiej odpowiadalnosci bez kary
ODPOWIADALNOSC_PLIK = DATA_DIR / "odpowiadalnosc.json"

# DLUGOSC KOMENTARZA POD CUDZYM WPISEM (28.10.2026): wskazowka dla modelu, nie sufit. Dol 40 slow, bo
# komentarze krotsze niz ok. 40 slow maja u innych o 4-9 pkt proc. mniejsza szansa na polubienie (w naszych
# danych prawie ich nie ma: 0,7%); gora 70 jak dotad. Odpowiedzi czytelnikom maja wlasna skale (`widelki_odpowiedzi`).
KOMENTARZ_CEL_SLOW = "40–70"
# E23, ramie „on": w ilu komentarzach prompt kaze zakonczyc JEDNYM prawdziwym pytaniem (po tezie, nie zamiast
# niej). Los po adresie celu, stale — ale CZESTOSC jest ustalona kodem, nie prosba w prompcie. Dzis ok. 8-10%
# naszych komentarzy ma pytanie; analiza sugeruje 20-30% (pytanie podnosi odpowiedz autora o ok. 5 pkt proc.,
# a polubienia lekko obniza, wiec nie w kazdym).
MANIERA_PYTANIE_UDZIAL = 0.25

# HISTORIA KONTA W KOMENTARZU (E23, ramie „on"; 28.10.2026) — prawdziwa ciaglosc zamiast
# wymyslonych przezyc: wlasne, opublikowane wpisy na ten sam temat, z ktorych konto
# moze wyciagac wnioski („pisalismy o tym 20.10, to zmienia..."). Bez modelu.
HISTORIA_KONTA_OKNO_DNI = 60
HISTORIA_KONTA_WPISOW = 2
HISTORIA_KONTA_MIN_PODOBIENSTWA = 0.13    # cosinus wektorow slow wazonych idf (typowy cel: 0,08; ta sama historia: >= 0,13; 0,12 przepuszczalo luzne skojarzenia)
HISTORIA_KONTA_MIN_RZADKICH = 2           # i tyle wspolnych RZADKICH terminow (slowo z <= max(3, 5%) wpisow albo liczba)
HISTORIA_KONTA_ZNAKI = 650               # ile znakow jednego wpisu idzie do promptu (mediana notki: 571; stanowisko stoi na koncu)
HISTORIA_KONTA_BLOK_ZNAKOW = 2500        # sufit calego bloku (skracane sa WPISY, nie zasada uzycia)

# N1 — CIEN PAMIECI (1.11.2026, wlasciciel: bot ma miec pamiec, osobowosc i cele; najpierw CIEN). Dla kazdego komentarza
# (oba ramiona E23) `pamiec_cien` zapisuje do `data/pamiec_cien.jsonl`, co wstrzyknelaby SUROWA pamiec wlasnej historii
# (`historia_konta`) przy kilku progach — BEZ wplywu na tekst i bez modelu. Nie zapisuje tekstu celu (cudzego), tylko hash
# i dlugosc. Profil „produkcja" jest brany z `HISTORIA_KONTA_*`, wiec nie moze sie rozjechac z tym, co dostaje E23 „on".
# Profil: (nazwa, min. podobienstwo, min. rzadkich terminow, ile pozycji).
# Wylacznik: False. Plan i protokol oceny: WSPOLNY_PLAN.md (wspolny plan z sesja badawcza, wersja 1.1), `docs/KARTA_AGENTA.md`.
PAMIEC_CIEN = True
PAMIEC_CIEN_PROFILE = (("luzny", 0.08, 1, 3), ("szeroki", 0.05, 0, 5))
PAMIEC_CIEN_PULA = 50                    # ile kandydatow bierze najluzniejsze zapytanie, zanim je rozdzielimy na profile

# PAMIEC PROCEDURALNA (6.12.2026, wlasciciel) — opcjonalny, PRYWATNY modul w `prywatne/pamiec_proc/` (ignorowany przez
# git; repo jest publiczne). Publiczny haczyk `pamiec_proc.py` bez tego katalogu nic nie robi. Tryby:
#   "off" — haczyk nie robi NIC (prompt pisarza i przebieg identyczne jak przed zmiana),
#   "on"  — epizody, weryfikacja etapow, wznawianie przerwanych artykulow i blok pamieci w prompcie pisarza,
#   "ab"  — jak "on", ale ramie (blok pelny albo pusty) losowane stale z numeru przebiegu; oba ramiona widza
#           ten sam naglowek bloku, rozni sie tylko jego zawartosc.
# Natychmiastowe wylaczenie bez commita: zmienna `NIE_PAMIEC_PROC=off` albo plik `data/PAMIEC_PROC_STOP`.
PAMIEC_PROC = "off"

# R1 — REDAKTOR W CIENIU (1.11.2026): cotygodniowy dziennik decyzji redakcji (`redaktor.py`) z danych `co_dziala`: obserwacje,
# propozycje, przewidywania i ich rozliczenie. NIC nie zmienia w tematach, stylu, dlugosci ani w zadnym tekscie (wykonywanie
# propozycji to R2, po protokole oceny i poza oknem bazowym pamieci). Wylacznik: False.
REDAKTOR_CIEN = True

# PERSONA „Marit” (2.11.2026; `persona.py`, kanon w `persona/marit_v0.md`). WYLACZONA domyslnie: dopoki flaga jest False, zaden prompt ani tekst sie
# nie zmienia. `PERSONA_PROMPTY` = nazwy promptow (bez .md), do ktorych idzie blok persony; etap 1 to tylko pas notek z zycia (`notka_zycie`),
# komentarze i artykuly dochodza pozniej. Persona wchodzi w zycie tylko, gdy publiczne bio zawiera zdanie ujawnienia (bramka fail-closed).
# WLACZONA 13.11.2026 (etap 1b, wlasciciel: „ok to wprowadz to"): jedna notka z zycia na dobe; komentarze i odpowiedzi BEZ persony.
# Wycofanie: PERSONA = False (jedna linia).
PERSONA = True
PERSONA_ZYCIE = False                       # pas notek z zycia (jedna na dobe), tylko gdy PERSONA jest wlaczona
PERSONA_PROMPTY: tuple[str, ...] = ("Notka_zycie.md",)   # nazwy plikow promptow, ktore dostaja blok persony (etap 1: tylko notka z zycia)
PERSONA_HANDLE = SUBSTACK_HANDLE              # bramka na bio czyta profil TEGO konta (druga kopia ma wlasny uchwyt w .env)

# ZYWY WATEK POD NOTKA (1.10.2026). Przy wieku celu ~7,5 h NIE wybierala notki
# z mediana 3 reakcji i 0 komentarzy — 8% jej komentarzy dostawalo reakcje,
# mediana 1 wyswietlenie. Komentarz pod zywym watkiem (reakcje i komentarze
# przed nim) czyta wielokrotnie wiecej osob. Zywe ida najpierw, ciche
# (0 reakcji i 0 komentarzy) odpadaja przed platna ocena celow.
ZYWY_WATEK_KOMENTARZY = 2
ZYWY_WATEK_REAKCJI = 5

# SLABA NOTKA ODPADA, NIE TYLKO CICHA (19.10.2026, decyzja wlasciciela). Zmierzone
# na komentarzach z 28.09-16.10 (pomiar po 72 h): pod notkami starszymi niz 2 h
# z co najmniej 5 reakcjami srednia geometryczna to 5,4 wyswietlenia (n=93),
# pod slabszymi 2,4 (n=39), a pod takimi, ktore maja <5 reakcji i dopiero
# komentarze, 2,9 (n=13) — wiec prog stoi na REAKCJACH. U drugiego konta podzial
# wychodzi tak samo (rejestr lokalny). Mlodsze niz `SWIEZY_CEL_MIN` przechodza bez progu:
# reakcje dopiero sie zbieraja, a takie cele bada E15. Sito: `kanal.slaby_watek`.
MIN_REAKCJI_CELU_NOTKI = 5

# NAJWYZEJ TYLE KOMENTARZY + RESTACKOW U JEDNEGO AUTORA W 7 DNI (1.10.2026).
# Zmierzone 24-30.09: jeden autor dostal 16 komentarzy w tydzien, inny 6
# restackow. Taki rytm wyglada na automat, a regulamin Substacka zakazuje
# sztucznej aktywnosci. Odpowiedzi w rozmowie (ktos odpisal nam) sie nie licza.
MAKS_DZIALAN_U_AUTORA_7_DNI = 3

# HASLA, KTORYMI AGENT SZUKA NOWYCH KONT. Kanal czytelnika pokazuje tylko to,
# co juz znamy, wiec sam z siebie nie przyprowadzi nikogo nowego — a wlasnie
# o nowych ludzi chodzi. Wyszukiwarka Substacka oddaje konta spoza naszego kregu.
#
# DZIESIATY RAZ TA SAMA CHOROBA: ZOSTALOSC PO EPOCE PRZEDMIOTOW.
#
# Do 31 sierpnia 2026 wszystkie osiemnascie hasel opisywalo POPRZEDNIE pismo:
# „food labeling rules", „packaging regulation", „building codes regulation",
# „transport standards"... ANI JEDNO nie dotyczylo AI — piec dni po
# przestawieniu konta i po poprawieniu dwudziestu blokow w dziewieciu promptach,
# po wyczyszczeniu banku tematow i po zaostrzeniu reguly celow.
#
# SKUTEK BYL DOKLADNIE ODWROTNY DO WYGLADU. Agent szukal „przepisow
# o etykietowaniu zywnosci", dostawal posty o etykietowaniu zywnosci, po czym
# regula `cele.md` — poprawnie — odrzucala je wszystkie, bo nie dotycza AI.
# W logu wygladalo to na wybrednosc modelu:
#     [cele] warte komentarza: 0/15
#     [cele] warte komentarza: 1/13
# a bylo szukaniem nie tego, czego trzeba. System nie zawodzil w znajdowaniu;
# szukal zlej rzeczy i poprawnie odrzucal to, co znalazl.
#
# Hasla opisuja teraz NASZ rewir: AI i to, co ona zmienia w pracy, prawie,
# pieniadzach i zaufaniu. Nie sama technika — pod postem o rozmiarze modelu nie
# mamy nic do dodania. Losujemy kilka przy kazdym przebiegu, zeby nie wracac
# ciagle do tej samej niszy.
HASLA_SZUKANIA = (
    # rdzen: systemy AI i ich dzialanie w swiecie
    "AI agents", "AI regulation", "AI safety", "machine learning in production",
    "large language models", "AI policy", "AI evaluation", "model deployment",
    # gdzie AI dotyka ludzi — tu sa czytelnicy, nie sami inzynierowie
    "AI and work", "AI hiring", "algorithmic decision making",
    "automated decisions", "AI copyright", "AI and privacy",
    "content moderation AI", "AI in healthcare", "AI and education",
    # pieniadze i wladza wokol AI
    "AI startups", "AI infrastructure", "data centers energy",
    "AI chips", "training data", "open source AI", "AI accountability",
)
# PIEC, NIE TRZY. Przy trzech haslach na przebieg i osiemnastu w puli agent
# ogladal jedna szosta rewiru na raz — a po zaostrzeniu reguly celow (tylko
# posty o AI) waska pula zamieniala sie w zero kandydatow. Zmierzone 31 sierpnia:
# 13-17 obejrzanych, 0-3 warte komentarza, przy planie pietnastu.
ILE_HASEL_NA_PRZEBIEG = 5

# ILE RAZY SZUKAC CELOW W JEDNYM PRZEBIEGU, zanim odpuscimy.
#
# „Niech szuka, az znajdzie" bez ogranicznika znaczy „w nieskonczonosc", a kazda
# runda to jedno platne wywolanie oceny celow (~3 centy). Cztery rundy przy
# pieciu haslach kazda to dwadziescia hasel na przebieg — cala pula — wiec
# piata i tak nie miala by czego dolozyc.
#
# Petla konczy sie WCZESNIEJ, gdy wyszukiwarka przestaje oddawac nowe adresy
# albo gdy skonczy sie czas przebiegu. Ogranicznik jest sufitem, nie celem.
RUNDY_SZUKANIA_CELOW = 4

# Odpowiedzi POD WLASNYMI tresciami sa poza limitami dziennymi. Decyzja
# wlasciciela i jest sluszna: limit chroni przed wygladaniem na spamera u obcych,
# a u siebie jest sie gospodarzem. Pytanie bez odpowiedzi pod wlasnym artykulem
# szkodzi bardziej niz dziesiec komentarzy za duzo — czytelnik, ktory poswiecil
# czas i nie dostal odpowiedzi, nie wraca.
ODPOWIEDZI_POZA_LIMITEM = True

# Do ilu komentarzy odpowiadamy BEZ wybierania. Przy dwoch odpowiada sie obu.
# Przy dwustu odpowiedz pod kazdym wyglada jak maszyna — nawet gdy kazda jest
# dobra — wiec powyzej tego progu agent wybiera najwazniejsze, z pierwszenstwem
# dla niezgody: nieodpowiedziany zarzut zostaje ostatnim slowem.
# POLITYKA ZALEZNA OD SKALI, decyzja wlasciciela.
#
# Swieze konto zyje z rozmowy: ktos komentuje, my odpowiadamy, watek rosnie
# i algorytm to lubi. Przy pieciu komentarzach odpowiada sie WSZYSTKIM i to jest
# najtansza rzecz, jaka male konto moze zrobic dla swojego zasiegu.
#
# Przy pieciudziesieciu odpowiedz pod kazdym wyglada jak maszyna i przestaje byc
# rozmowa. Wtedy bierzemy te NAJBARDZIEJ ZYWE: najwiecej polubien i najwiecej
# odpowiedzi pod soba, bo tam siedzi dyskusja, ktora warto ciagnac.
ODPOWIADAJ_WSZYSTKIM_DO = 5      # male konto: kazdemu, bez wyjatku
WYBIERAJ_POWYZEJ = 20            # powyzej tego liczy sie juz popularnosc watku
MAX_ODPOWIEDZI_MALE = 6
MAX_ODPOWIEDZI_DUZE = 8


# Zapas na myślenie dostają WSZYSTKIE etapy, nie tylko Claude'owe: modele
# DeepSeek v4 też rozumują, a tokeny rozumowania liczą się do sufitu wyjścia.
# Odsiew ucięło na 2057 tokenach dokładnie z tego powodu.
MAX_TOKENS = {
    purpose: ceiling + THINKING_HEADROOM_TOKENS
    for purpose, ceiling in MAX_TOKENS.items()
}
# Te sufity juz obejmuja rozumowanie. Nie dodajemy kolejnych 28 tysiecy tokenow.
MAX_TOKENS.update({"investigation": 6000, "investigation_search": 6000,
                   "investigation_extract": 8000, "discovery_recovery": 6000})
# SLEDZTWO — FALA 1 (25.10.2026, kontrakt): etapy z WYLACZONYM rozumowaniem
# (`DEEPSEEK_MYSLENIE`) dostaja sufit doslownie, jak trzy wyzej — zapas na
# rozumowanie nie ma tu czego pokrywac, a sufit wyznacza tez termin wywolania
# (`timeout_for`). Ksiega: paczka pieciu pytan ze statusami i cytatami;
# naprawa naglowka: jedno zdanie; porownanie wnioskow i wiernosc notki: krotka
# lista par albo zdan.
# RECENZJA 25.10.2026: termin wywolania liczy sie z sufitu (`timeout_for`) — przy 600/1500 tokenach
# wychodzilo 29-72 s, a bezpiecznik dwoch zawieszen (`ZAWIESZEN_DO_WYLACZENIA`) wylaczylby wolnego
# DeepSeeka na caly przebieg dzienny (factcheck, notki z banku, komentarze). Przy wylaczonym
# rozumowaniu nieuzyty sufit nic nie kosztuje.
MAX_TOKENS.update({"ksiega": 6000, "investigation_document": 6000,
                   "naglowek_naprawa": 6000, "ten_sam_punkt": 6000,
                   "wiernosc_notki": 6000})

# --- terminy -----------------------------------------------------------------
# Termin musi pokryć własny sufit tokenów. Zmierzone: mediana 16,08 ms na token
# wyjściowy (19 rozliczonych przebiegów, R² 0,98). Poprzedni agent ustawił 60 s
# przy suficie 4096 tokenów, co jest arytmetycznie niemożliwe (65,9 s potrzebne).

MS_PER_OUTPUT_TOKEN = 16.08
TIMEOUT_MARGIN = 1.5


# Twardy sufit na JEDNO wywolanie. Bez niego wyliczenie z sufitu tokenow dawalo
# 965 sekund, a przy wyszukiwaniu razy trzy — 48 MINUT. Jedno zawieszone
# wywolanie blokowaloby caly dzien, a systemd ubilby przebieg po godzinie
# w polowie roboty, zostawiajac dzien zrobiony do polowy.
MAX_TIMEOUT_S = 300


def timeout_for(max_tokens: int) -> float:
    """Termin w sekundach, który realnie pokrywa podany sufit tokenów.

    Ograniczony twardo: wyliczenie z sufitu dawało 965 sekund, a przy
    wyszukiwaniu razy trzy — 48 minut na JEDNO wywołanie. Jedno zawieszenie
    blokowałoby cały dzień, a `systemd` ubiłby przebieg po godzinie w połowie
    roboty. Lepiej stracić jedną notkę niż resztę dnia.
    """
    return min(round(max_tokens * MS_PER_OUTPUT_TOKEN / 1000 * TIMEOUT_MARGIN, 1),
               MAX_TIMEOUT_S)


# --- pobieranie --------------------------------------------------------------
# Odpowiedź 200 bywa nie dokumentem, tylko wyzwaniem. Te frazy złapały trzy realne
# odmowy przy pierwszym przebiegu starego agenta. Blokadę wykrywamy i zapisujemy
# jako nieudane pobranie — NIGDY jej nie omijamy.

REFUSAL_PHRASES = (
    "you have been blocked",
    "access denied",
    "are you a robot",
    "verify you are human",
    "enable javascript and cookies",
    "unusual traffic",
    "captcha",
    "request has been flagged",
    "programmatic access to these sites is limited",
)

FETCH_TIMEOUT_S = 30.0
# ILE ZNAKOW MUSI ODDAC STRONA, ZEBY LICZYC SIE JAKO ZRODLO.
#
# Bylo 400 i to bylo za malo w sposob, ktory widac dopiero na przebiegu.
# Zmierzone 25 sierpnia 2026 na artykule o automatycznym wykrywaniu naduzyc
# w zasilkach, dziewiec zrodel:
#
#     amnesty.nl                      146038 znakow   12 fragmentow   2 liczby
#     hrw.org                          81669           11             10
#     documents.uow.edu.au              7891
#     cdn.greens.org.au                 3275
#     autoriteitpersoonsgegevens.nl      716            3              0
#     openresearch-repository.anu.edu.au 483            2              0
#
# Obie strony ponizej tysiaca znakow oddaly ZERO liczb, a mimo to weszly do
# bilansu jako pelnoprawne zrodla pierwotne — jedna z nich dostala nawet
# trafnosc 0.80. To sa banery zgody i strony tytulowe repozytoriow, z ktorych
# klasyfikator wyciaga "fragmenty" ze stopki.
#
# Prog 1500 lezy w przerwie: odrzuca obie zajawki, przepuszcza najmniejsze
# realne zrodlo z tego przebiegu (3275). Nie stawiam go wyzej, bo krotkie
# dokumenty urzedowe — zawiadomienie, postanowienie, nota — bywaja prawdziwe.
FETCH_MIN_CHARS = 1500
FETCH_USER_AGENT = "Mozilla/5.0 (compatible; NothingIsAccidental/1.0; +editorial research)"

# --- zapora przed platnym wywolaniem z testu ---------------------------------
# `tests/conftest.py` chroni przed platnymi testami TYLKO POD PYTESTEM. A nasze
# darmowe testy chodza petla po plikach (`tests/URUCHOM.md`):
#
#     for t in agent-v2/tests/test_*.py; do python "$t"; done
#
# W tej petli conftest NIE WYKONUJE SIE WCALE. Test, ktory zapomni podstawic
# atrape pod `llm.call`, siega wiec po prawdziwy klucz z `.env` i placi — a
# jedynym sladem jest wiersz w tabeli `calls`, ktorego nikt nie oglada. To jest
# ta sama klasa bledu co „ostrzezenie w dokumencie nie jest bramka", opisana
# w samym conftescie.
#
# Rozpoznajemy po SCIEZCE URUCHOMIONEGO PROGRAMU, a nie po zmiennej srodowiskowej,
# bo zmienna trzeba pamietac, a sciezka jest faktem. Testy platne leza w
# `tests/platne/` i maja placic — te przechodza.
def _w_darmowym_tescie() -> bool:
    """Czy uruchomiony program to test, ktory NIE MA prawa placic."""
    import sys as _sys
    try:
        sciezka = Path(_sys.argv[0]).resolve()
    except Exception:
        return False
    czesci = [c.lower() for c in sciezka.parts]
    return "tests" in czesci and "platne" not in czesci


# Jedna nazwa, dwie zapory. Wykrywanie sluzy juz nie tylko pieniadzom: darmowy
# test nie ma tez prawa DOPISYWAC DO PRODUKCYJNYCH DANYCH.
#
# Zmierzone 2 wrzesnia 2026 na serwerze: `agent-v2/data/tematy_przegrane.json`
# mial 400 wpisow (czyli sufit `ILE_PRZEGRANYCH_TRZYMAMY`), z czego 294 to byly
# ATRAPY Z TESTOW — „A", „B", „The Soap That Says Antibacterial" i trzy inne, po
# 49 sztuk kazda. `test_wybor_tematu.py` wola `stages.pick_topic`, ta wola
# `zapisz_przegranych`, a sciezka byla liczona z `config.DATA_DIR`. Kazde
# uruchomienie zestawu na serwerze wypychalo z bufora prawdziwe przegrane
# tematy. Odcisk calego katalogu przed i po pokazal, ze to JEDYNY taki plik na
# 68 — ale jeden wystarczy, zeby dziennik diagnostyczny przestal cokolwiek
# znaczyc.
W_TESCIE = _w_darmowym_tescie()

# Test platny albo swiadomy skrypt moze to podniesc: `config.WOLNO_WOLAC_MODEL = True`.
WOLNO_WOLAC_MODEL = not W_TESCIE

# Trzecia zapora tej samej rodziny: darmowy test nie ma prawa OTWORZYC
# produkcyjnej bazy. Patrz `uzyj_katalogu_danych` i `db.connect`.
WOLNO_TKNAC_PRODUKCYJNA_BAZE = not W_TESCIE


# --- jedno przekierowanie zamiast dwudziestu recznych ------------------------
# CO BYLO ZLE. `DB_PATH` jest liczone RAZ, przy imporcie, z `DATA_DIR`. Test,
# ktory podstawia `config.DATA_DIR = katalog_tymczasowy`, NIE zmienia przez to
# `config.DB_PATH` — ta nadal celuje w produkcyjna baze. Zmierzone 2 wrzesnia
# 2026 na tym repozytorium: 21 plikow testowych przestawialo `DATA_DIR`, a tylko
# 4 przestawialy takze `DB_PATH`.
#
# I NIE CHODZI TYLKO O BAZE. Stalych liczonych przy imporcie z `DATA_DIR` jest
# w tym kodzie 25 poza `config.py` — jedenascie w `stages.py`, siedem
# w `browser.py`, reszta w `alarm.py`, `norma.py`, `kanal.py`, `run.py`,
# `aktualne_modele.py` i `kopia_subskrybentow.py`. Kazda z nich to ta sama
# pulapka co `DB_PATH`: przestawienie `DATA_DIR` po imporcie nie rusza zadnej.
# Dokladnie tedy weszly atrapy do `tematy_przegrane.json`
# (`stages.PRZEGRANE_TEMATY`).
#
# DLATEGO NIE MA TU LISTY NAZW. Lista wymaga pamietania o dopisaniu do niej, a
# ten projekt ma udokumentowane, ze proba w dokumencie nie jest bramka.
# Zamiast tego przechodzimy po JUZ ZAIMPORTOWANYCH modulach projektu i
# przestawiamy KAZDA sciezke lezaca pod starym katalogiem danych. Nowa stala
# pochodna dopisana jutro w `stages.py` przeniesie sie sama, bez zmiany tutaj.


def pod_produkcyjnymi_danymi(sciezka) -> bool:
    """Czy ta sciezka lezy w PRAWDZIWYM katalogu danych (takze w podkatalogu).

    Swiadomie szerzej niz `stages._pisze_do_produkcji`, ktore porownuje samego
    rodzica: baza moglaby zostac przeniesiona do podkatalogu i zapora
    przestalaby ja widziec, nie mowiac o tym ani slowa.
    """
    try:
        s = Path(sciezka).resolve()
    except Exception:
        return False
    korzen = Path(PRODUKCYJNY_KATALOG_DANYCH).resolve()
    return s == korzen or korzen in s.parents


def _moduly_projektu():
    """Zaimportowane moduly z `agent-v2/`, bez samych testow."""
    import sys as _sys

    korzen = AGENT_DIR.resolve()
    testy = (korzen / "tests").resolve()
    for modul in list(_sys.modules.values()):
        plik = getattr(modul, "__file__", None)
        if not plik:
            continue
        try:
            p = Path(plik).resolve()
        except Exception:
            continue
        if korzen not in p.parents:
            continue
        if testy == p.parent or testy in p.parents:
            continue
        yield modul


def uzyj_katalogu_danych(katalog, utworz: bool = True):
    """Przestawia `DATA_DIR` I KOMPLET sciezek z niego policzonych.

    Jedyna poprawna droga do podstawienia katalogu danych w tescie. Oddaje
    zdjecie poprzednich wartosci — podaj je `przywroc_katalog_danych`, zeby
    cofnac zmiane w `finally`.

        stare = config.uzyj_katalogu_danych(kat)
        try:
            ...
        finally:
            config.przywroc_katalog_danych(stare)

    `utworz=False` dla testow, ktore sprawdzaja zachowanie przy BRAKUJACYM
    katalogu danych — inaczej samo przekierowanie tworzylo by katalog i test
    mierzylby cos innego, niz mysli.

    Rusza trzy rzeczy: stale w `config`, sciezki-atrybuty w zaimportowanych
    modulach projektu i nic wiecej. Sciezki spoza katalogu danych (`PROMPTS_DIR`,
    `STYLE_CORPUS`, `ENV_PATH`) zostaja nietkniete celowo — nie sa danymi konta.
    """
    global DATA_DIR, DB_PATH, ARTICLES_DIR

    nowy = Path(katalog).resolve()
    if utworz:
        nowy.mkdir(parents=True, exist_ok=True)
    stary = Path(DATA_DIR).resolve()

    def przeniesiona(wartosc):
        """Ta sama sciezka wzgledem NOWEGO katalogu — albo None, gdy nie nasza."""
        try:
            p = Path(wartosc).resolve()
        except Exception:
            return None
        if p == stary:
            return nowy
        if stary in p.parents:
            return nowy / p.relative_to(stary)
        return None

    zdjecie = {"__config__": {}, "__moduly__": []}

    for nazwa in ("DATA_DIR", "DB_PATH", "ARTICLES_DIR"):
        zdjecie["__config__"][nazwa] = globals()[nazwa]
    DATA_DIR = nowy
    DB_PATH = przeniesiona(zdjecie["__config__"]["DB_PATH"]) or (nowy / "agent-v2.db")
    ARTICLES_DIR = przeniesiona(zdjecie["__config__"]["ARTICLES_DIR"]) or (nowy / "articles")

    for modul in _moduly_projektu():
        if modul.__name__ == "config":
            continue
        for nazwa, wartosc in list(vars(modul).items()):
            if not isinstance(wartosc, Path):
                continue
            cel = przeniesiona(wartosc)
            if cel is None:
                continue
            zdjecie["__moduly__"].append((modul, nazwa, wartosc))
            setattr(modul, nazwa, cel)

    return zdjecie


def przywroc_katalog_danych(zdjecie) -> None:
    """Cofa `uzyj_katalogu_danych`. Bez tego nastepny test dziedziczy podmiane."""
    global DATA_DIR, DB_PATH, ARTICLES_DIR

    if not zdjecie:
        return
    for modul, nazwa, wartosc in zdjecie.get("__moduly__", []):
        setattr(modul, nazwa, wartosc)
    stale = zdjecie.get("__config__", {})
    if "DATA_DIR" in stale:
        DATA_DIR = stale["DATA_DIR"]
    if "DB_PATH" in stale:
        DB_PATH = stale["DB_PATH"]
    if "ARTICLES_DIR" in stale:
        ARTICLES_DIR = stale["ARTICLES_DIR"]


# --- naprawa zamiast blokady i zamiast ciecia --------------------------------
# 1 wrzesnia 2026 o 19:46 poszla notka z liczba, ktora nasze wlasne sprawdzenie
# faktow obalilo PRZED wysylka. W logu stalo „! OBALONE: Nuro logged thirty
# times the takeovers of Zoox", notka i tak wyszla, a rachunek z jej wlasnych
# liczb daje 93,9 raza, nie trzydziesci. Notka typu SPROSTOWANIE i formy LICZBA
# opublikowala zla liczbe.
#
# Byly do wyboru trzy drogi i dwie sa zamkniete decyzja wlasciciela: BLOKADA
# (notka nie wychodzi — nic nie ma czekac na czlowieka) oraz CIECIE (zdanie
# znika — nic nie ma byc wycinane). Zostaje trzecia: NAPRAWIC. Model dostaje
# wlasny tekst, zarzut i material dowodowy, i oddaje to samo zdanie prawdziwe.
#
# NAPRAWIAMY WYLACZNIE TO, CZEMU ZAPIS PRZECZY — `refuted` i `outdated`. NIE
# naprawiamy `unverified`, i to jest najwazniejsza granica w tym bloku:
# „nie znalazlem potwierdzenia" nie daje modelowi zadnego materialu, wiec
# polecenie „popraw to" jest zaproszeniem do WYMYSLENIA liczby, ktora przejdzie.
# Naprawa bez dowodu produkuje falsz pewniejszy siebie niz ten, ktory naprawia.
# `unverified` zostaje wiec tym, czym byl: linia w logu.
NAPRAWA_OBALONYCH = True

# Ile napraw najwyzej w jednym przebiegu. Kazda to dwa platne wywolania
# (przepisanie plus PONOWNE sprawdzenie), wiec bez sufitu zly dzien potrafi
# dolozyc do rachunku wiecej niz caly etap, ktory naprawia.
NAPRAW_NA_PRZEBIEG = 4

# SPOJNOSC NOTKI SERII Z DZIENNIKIEM (27.10.2026, `spojnosc.py`, wlasciciel: „ok niech tak bedzie”).
# Notki serii leza w kolejce kilka dni, a pisarz widzi tylko karte swojego sledztwa — nie to, co w tym czasie
# wyszlo pod naszym nazwiskiem. 506-2 przeczyla 499-1 i 499-4, i nikt tego nie zlapal, bo sprawdzenie faktow
# szuka w SIECI, nie w naszym dzienniku. Sprawdzenie dzieje sie przy publikacji, na aktualnym dzienniku.
# To NIE jest bramka: potwierdzona sprzecznosc idzie do tej samej naprawy co obalony fakt (jedna proba,
# ponowne sprawdzenie), a gdy naprawa sie nie uda, notka wychodzi, z zapisem w dzienniku.
SPOJNOSC_Z_DZIENNIKIEM = True
SPOJNOSC_OKNO_DNI = 21          # jak daleko wstecz szukamy naszych notek
SPOJNOSC_KANDYDATOW = 12        # ile najbardziej powiazanych notek idzie do porownania
SPOJNOSC_MIN_WSPOLNYCH = 3      # ile wspolnych slow tresci (liczba liczy sie za dwa), zeby notka byla kandydatem
SPOJNOSC_MAKS_PAR = 3           # ile znalezisk bierze potwierdzenie
SPOJNOSC_PRZEBIEGI = 2          # ile niezaleznych przebiegow wykrywania (wyniki sie sumuja; wykrywanie jest losowe)

# --- bramki jakości ----------------------------------------------------------
# NIC NIE BLOKUJE. Bramki są zgłaszane właścicielowi jako uwagi do przeczytania;
# artykuł powstaje zawsze i trafia do szuflady. („Te cztery" stało tu do
# 1 września 2026 i przeczyło zdaniu trzy wiersze niżej: bramek jest trzynaście
# deterministycznych i cztery obserwacyjne.)

# USUNIETA 2026-08-20 lista FLAGGED_GATES. Wymieniala CZTERY bramki, nie byla
# przez nic czytana, a bramek jest dzis trzynascie deterministycznych i cztery
# obserwacyjne. Nieaktualna lista, ktorej nikt nie uzywa, jest gorsza niz jej
# brak: opisuje system, ktory przestal istniec. Zrodlem prawdy jest
# `gates.deterministic_floors`.

# Jedno podejście. Bez przepisywania — to tam paliły się pieniądze i tam dwie
# bramki starego agenta odpowiedziały różnie na to samo pytanie. Zasada zostaje,
# stala ATTEMPTS = 1 usunieta 2026-08-20: nic nie petlilo, wiec nie bylo czego
# ograniczac, a liczba sugerowala mechanizm, ktorego nie ma.


# --- ruch koncowy i szerokosc drugiego aktu --------------------------------
# Dwa artykuly napisane PO naprawie szamponu (0017 "The Gas You Didn't Buy",
# 0019 "The Yellow Light...") wyszly z identycznym szkieletem: ten sam
# drogowskaz przed paralelami ("once you see this shape, it turns up
# everywhere"), dokladnie trzy paralele, akapit o granicach zapowiedziany
# meta-zdaniem, zamkniecie "sprawdz to u siebie". Zaden z tych ruchow nie jest
# bledem osobno; bledem jest to, ze wypadaja za kazdym razem tak samo, bo
# pisarz.md je zamowil. Powtarzalna forma jest sygnalem maszyny dokladnie tak
# samo jak powtarzany mechanizm w szamponie. Wiec losujemy — tak jak przy
# notkach z NOTE_FORM.
RUCHY_KONCOWE = {
    "DO_SPRAWDZENIA": (
        "Close by handing the reader something observable in their own life — "
        "a thing to look at, count or compare, where the mechanism will show "
        "through. Do not promise what they will find."
    ),
    "GDZIE_KONCZY_SIE_ZAPIS": (
        "Close on the boundary of what is documented: name the one question "
        "the record does not answer and say plainly why nobody answering it "
        "publicly is a fact about the arrangement, not an accident."
    ),
    "KTO_NA_TYM_STOI": (
        "Close on the party the arrangement serves. Not an accusation — just "
        "the plain sentence naming who carries the cost and who is spared it, "
        "left standing without commentary."
    ),
    "GDYBY_INACZEJ": (
        "Close by describing the version of this that could have been built "
        "instead, and what it would have cost whom. Make the current design "
        "visible as a choice by putting one alternative next to it."
    ),
    "POWROT_DO_ZACZEPU": (
        "Close by returning to the exact image or belief you opened with and "
        "showing it changed — same object, different thing to look at now. No "
        "summary of the argument in between."
    ),
    "CENA_MECHANIZMU": (
        "Close on what this costs when it fails or when it is applied to "
        "someone it was not designed for. One case, concrete, then stop."
    ),
}

RUCH_KONCOWY_MIX = ("DO_SPRAWDZENIA", "KTO_NA_TYM_STOI", "POWROT_DO_ZACZEPU",
                    "GDZIE_KONCZY_SIE_ZAPIS", "CENA_MECHANIZMU", "GDYBY_INACZEJ")

# Ile paraleli w drugim akcie. Trzy wyliczone po kolei czytaja sie jak lista;
# jedna rozwinieta na dwa akapity czyta sie jak mysl. Chcemy obu, na zmiane.
ILE_PARALELI_WAGI = {1: 4, 2: 4, 3: 3}

OPIS_LICZBY_PARALELI = {
    1: ("ONE parallel, developed properly — two paragraphs on a single other "
        "domain where this logic runs, close enough to follow all the way "
        "down. One thought, not a catalogue."),
    2: ("TWO parallels, a paragraph each. Pick two that fail differently, so "
        "the pair says something a single example could not."),
    3: ("THREE parallels, briskly — but they must escalate. If the third is "
        "interchangeable with the first, you have written a list; cut it to "
        "two."),
}


# CZEGO KAZDY FINAL ZADA OD KARTY. Klucz -> nazwa pola, ktore musi byc niepuste.
#
# CO SIE DZIALO. `losowy_ruch_koncowy()` nie przyjmowal karty i nie mial jak
# sprawdzic, czy material uniesie wylosowane zakonczenie. Pisarz dostawal wiec
# polecenie w rodzaju „nazwij, kto ponosi koszt, a kto jest z niego zwolniony"
# albo „opisz wersje, ktora mozna bylo zbudowac zamiast tej, i ile kosztowalaby
# kogo" — przy karcie, ktora zadnej z tych rzeczy nie zawiera. Model albo
# dopisywal poszkodowanego, albo improwizowal kontrfaktyczny koszt, albo
# domykal tekst dwa razy: raz merytorycznie, raz zeby spelnic polecenie.
#
# Zadanie finalu nie moze wymagac OSOBNEGO RESEARCHU. To jest zamkniecie
# tekstu, a nie nowa teza na ostatnim metrze.
#
# CZEGO TU NIE MA I DLACZEGO. `KTO_NA_TYM_STOI` i `CENA_MECHANIZMU` nie maja
# w karcie wlasnego pola — „kto ponosi koszt" i „co to kosztuje przy awarii"
# moga siedziec w dowolnym `confirmed_claims`. Nie zgaduje ich wykrywaczem
# tresci; zamiast tego stawiam PROG MATERIALU: karta z garscia twierdzen na
# pewno takiego zakonczenia nie uniesie, a bogata moze.
WYMOGI_FINALU = {
    "GDZIE_KONCZY_SIE_ZAPIS": ("not_established", "uncertain_claims"),
    "GDYBY_INACZEJ": ("parallel_mechanisms",),
}

# Ile potwierdzonych twierdzen musi miec karta, zeby uniesc final nazywajacy
# strone albo cene awarii. Polowa `CARD_MIN_CONFIRMED`, bo to sa zakonczenia
# wymagajace materialu ponad glowny mechanizm.
FINAL_PROG_TWIERDZEN = max(2, CARD_MIN_CONFIRMED // 2)
FINALY_NA_PROGU = ("KTO_NA_TYM_STOI", "CENA_MECHANIZMU")

# ZAKONCZENIE MOZE NIE BYC OSOBNYM RUCHEM. Krotki tekst wolno domknac ostatnim
# wyjasnieniem: wymuszona puenta na 420 slowach to doklejony moral, nie wniosek.
BEZ_PUENTY = ("BEZ_PUENTY",
              "End when the argument has reached its useful consequence. That "
              "final movement may need a paragraph, a sentence, or no separate "
              "ending at all. Do not add a closing device the article has not "
              "earned.")


def finaly_dostepne(card: dict | None = None) -> list[str]:
    """Zakonczenia, ktore TA karta uniesie. Bez karty — wszystkie."""
    if not isinstance(card, dict):
        return list(RUCH_KONCOWY_MIX)
    out = []
    for nazwa in RUCH_KONCOWY_MIX:
        pola = WYMOGI_FINALU.get(nazwa)
        if pola and not any(card.get(p) for p in pola):
            continue
        if (nazwa in FINALY_NA_PROGU
                and len(card.get("confirmed_claims") or []) < FINAL_PROG_TWIERDZEN):
            continue
        out.append(nazwa)
    return out


def losowy_ruch_koncowy(card: dict | None = None,
                        glebokosc: str = "RICH") -> tuple[str, str]:
    """Czym konczy sie TEN artykul — z tego, co material uniesie.

    Rowne szanse w obrebie dostepnych. Bez karty zachowuje sie jak dawniej,
    zeby wywolania spoza sciezki artykulu nic nie tracily.
    """
    import random

    dostepne = finaly_dostepne(card)
    # BRAK PUENTY JEST PELNYM WYBOREM przy krotkim tekscie — i jedynym, gdy
    # karta nie uniesie zadnego z zapisanych zakonczen.
    if (glebokosc or "").upper() == "THIN" or not dostepne:
        if BEZ_PUENTY[0] not in dostepne:
            dostepne = dostepne + [BEZ_PUENTY[0]]
    nazwa = random.choice(dostepne)
    if nazwa == BEZ_PUENTY[0]:
        return BEZ_PUENTY
    return nazwa, RUCHY_KONCOWE[nazwa]


def losowa_liczba_paraleli(glebokosc: str = "RICH") -> tuple[int, str]:
    """Ile paraleli w drugim akcie. Krotki artykul nigdy nie bierze trzech."""
    import random

    wagi = dict(ILE_PARALELI_WAGI)
    if (glebokosc or "").upper() != "RICH":
        wagi = {1: 5, 2: 3}
    ile = random.choices(list(wagi), weights=list(wagi.values()), k=1)[0]
    return ile, OPIS_LICZBY_PARALELI[ile]


# --- generatory tematow ------------------------------------------------------
# Mielismy 52 DZIEDZINY, czyli odpowiedz na pytanie GDZIE szukac, i zero
# wzorcow, czyli zadnej odpowiedzi na pytanie CZEGO. Model dostawal „przyroda,
# finanse, prawo" i sam musial zgadnac, co w tych obszarach jest ciekawe.
#
# Sprawdzone na wlasnych tekstach: szesc naszych artykulow trafia w PIEC
# roznych wzorcow ponizej, wiec siatka pokrywa to, co juz umiemy, i nazywa
# kilka, ktorych nie tknelismy. Generator x dziedzina to kilkaset komorek,
# a kazda produkuje kandydatow.
GENERATORY = {
    "MEASUREMENT": "A number that looks like a measurement but is a ratio, a band "
                   "or marketing. Probe: what number does this domain print on "
                   "things, and what is it actually the ratio of?",
    "MIRROR": "Two jurisdictions, opposite rules, each internally correct. Probe: "
              "where does another country do the exact opposite, and why is each "
              "one right at home?",
    "FAILURE": "An incident where the system behaved exactly as designed, and that "
               "is why it broke. Probe: what is the famous outage or accident here, "
               "and what did it reveal that was always true?",
    "DECIDER": "Someone chose this. They have a name and a date. Nobody knows "
               "either. Probe: who signed this off, in what year, and what were "
               "they optimising for?",
    "FOSSIL": "The constraint disappeared, the shape stayed. Probe: what is here "
              "only because of a machine or a law that no longer exists?",
    "MARGIN": "A limit that reads as stinginess is exactly what the calculation "
              "requires. Probe: what looks under-provisioned, and what calculation "
              "makes it precisely enough?",
    "FRAUD": "The feature is a fossil of one specific crime. Probe: what does this "
             "defend against, and who was the criminal that caused it to exist?",
    "QUEUE": "An order you did not know was designed. Probe: what is the invisible "
             "ordering here, and what is it optimising that is not your convenience?",
    "CONFESSION": "The standard admits its own imprecision, in writing. Probe: "
                  "where does the rulebook say 'this is approximate', and why did "
                  "it have to?",
    "SUBSIDY": "One price hides a transfer between groups. Probe: who is overpaying "
               "so that someone else can be served at all?",
    "ROUND_NUMBER": "The threshold is round because a committee rounded it. Probe: "
                    "is this a natural break or a negotiated one, and who was in "
                    "the room?",
    "BOUNDARY": "The system must rule on a moment that does not exist. Probe: what "
                "happens exactly at the edge — midnight, the date line, the instant "
                "of payment?",
    # DWA WZORCE POD WIELKIE PYTANIA, dopisane 25 sierpnia 2026.
    #
    # POMIAR, KTORY TO WYMUSIL. Ostatni przebieg ciekawostek oddal cztery dobre
    # fakty: ukryte tokeny rozumowania w o1 rozliczane jak wyjscie, cztery ceny
    # tego samego modelu Gemini, AlphaFold i miejsca wiazania, radiolodzy przy
    # mammografii. Kazdy z nazwanym decydentem i data. I ZERO z czterech stoi
    # pod pytaniem, ktore czytelnik zadaje sam z siebie („czy to rozumie", „czy
    # potrafi klamac") — a wlasnie takich pyta wlasciciel, wskazujac AI
    # Revolution, Wesa Rotha i „This Is IT".
    #
    # Przyczyna jest w siatce, nie w modelu: dwanascie wzorcow powyzej pyta
    # o LICZBE, JURYSDYKCJE, DECYDENTA i AWARIE. Zaden nie pyta o ZACHOWANIE
    # SAMEGO SYSTEMU, wiec model nie mial jak trafic tam nawet przypadkiem.
    #
    # DLACZEGO TO NIE SA DUPLIKATY — sprawdzone po kolei wobec calej dwunastki:
    #   SEEMING vs MEASUREMENT: MEASUREMENT startuje z liczby wydrukowanej na
    #     rzeczy i pyta, czego jest ilorazem. SEEMING startuje z ZACHOWANIA
    #     i pyta, czy w ogole istnieje liczba, ktora je rozstrzyga. Przeciwne
    #     kierunki, a druga polowa przypadkow nie ma zadnej liczby na wejsciu.
    #   UNBIDDEN vs FAILURE: FAILURE to „zachowal sie DOKLADNIE jak
    #     zaprojektowano i dlatego pekl". UNBIDDEN to dokladnie odwrotnie —
    #     nikt tego nie zaprojektowal. Wspolny jest tylko incydent.
    #   UNBIDDEN vs CONFESSION: CONFESSION wymaga, zeby regulamin sam sie
    #     przyznal NA PISMIE. UNBIDDEN obejmuje takze przypadek, w ktorym nikt
    #     sie nie przyznal i zachowanie znalazl ktos z zewnatrz.
    # Trzeciego nie dokladam: DECIDER („kto ustawil prog odmowy, nazwisko
    # i rok") juz obsluguje pytanie „czy model ma wlasne cele" od strony
    # czlowieka, ktory te cele wpisal, i nie potrzebuje blizniaka.
    # KONCOWKA PRZEPISANA PO KRYTYCE. Stalo tu „— or is there no such test yet,
    # and who says so?", czyli sonda zamawiala doslownie to, czego akapit obok
    # w prompcie zabrania: „jesli najmocniejsze, co masz pod spodem, to ze
    # ludzie sie nie zgadzaja, znalazles spor, a spory sa za darmo".
    # Brak testu jest dobrym znaleziskiem, ale musi byc UDOKUMENTOWANY brakiem
    # w dokumencie — pusta rubryka w karcie systemowej, zestaw ewaluacji, ktory
    # tego nie mierzy — a nie czyjas opinia, ze testu nie ma.
    "SEEMING": "A behaviour that reads as thinking, and the measurement that "
               "says what it is. Probe: what here looks like a mind at work, "
               "and which published test tells the appearance from the thing — "
               "or which evaluation suite, system card or audit visibly leaves "
               "that box empty?",
    "UNBIDDEN": "The system does something nobody specified, and its builders "
                "found out afterwards. Probe: what behaviour appeared that was "
                "not designed, who noticed it first, and what did they change "
                "once they had?",
}

ILE_GENERATOROW_NA_PRZEBIEG = 4

# Ile kandydatow-jednolinijkowcow zamawiamy, zanim cokolwiek napiszemy.
# Nadprodukcja jest obowiazkowa: piec notek z piatki pomyslow to mediana,
# piec z dwudziestu piatki to wybor.
KANDYDATOW_NA_PRZEBIEG = 25


def losowe_generatory(ile: int = 0) -> list[str]:
    """Ktore wzorce w tym przebiegu. Ten sam generator dwa dni z rzedu daje
    jednolity ksztalt, a jednolity ksztalt to podpis maszyny."""
    import random

    return random.sample(list(GENERATORY), k=min(ile or ILE_GENERATOROW_NA_PRZEBIEG,
                                                 len(GENERATORY)))


# --- co czytelnik trzyma w reku W TYM MIESIACU -------------------------------
# Najtansza dzwignia, jaka mamy, i nie mielismy jej wcale. Zwykla rzecz,
# ktorej ktos WLASNIE dotyka, bije zwykla rzecz w ogole: artykul o SPF
# w sierpniu to nie przypadek.
#
# Miesiace wg polkuli polnocnej, bo tam jest wiekszosc czytelnikow anglojezycznych.
# RYTM ROKU W TEJ DZIEDZINIE.
#
# Bylo tu dwanascie hasel konsumenckich: opony zimowe, filtry UV, rozliczenie
# podatku. Pod publikacje o AI to martwy balast — czytelnik nie „trzyma w reku"
# niczego, co zalezy od pory roku.
#
# Ale rok w tej dziedzinie MA rytm i jest on realny: konferencje, kwartalne
# wyniki producentow sprzetu, terminy w przepisach, cykl akademicki. To sa
# okresy WZMOZONEJ UWAGI, nie fakty do zacytowania — i tak sa opisane, bo
# terminy sie przesuwaja, a model tego nie czuje. Kazde haslo mowi GDZIE
# patrzec, a nie CO jest prawda.
W_TYM_MIESIACU = {
    1: "year-ahead predictions everywhere, CES hardware claims, budget and "
       "hiring plans set for the year",
    2: "earnings calls from chip and cloud companies, EU rules with dates "
       "attached, conference paper decisions",
    3: "GPU and hardware announcements, spring model releases, university "
       "admissions and what students are told about AI",
    4: "quarterly results, compute spending disclosed to investors, "
       "regulatory consultations closing",
    5: "big developer conferences and the demos shown at them, exam season "
       "and detection tools, summer internships",
    6: "developer conferences continuing, mid-year model releases, summer "
       "school and research internships beginning",
    7: "conference season in machine learning, half-year retrospectives, "
       "quiet-period releases",
    8: "back-to-school procurement, autumn model releases being trailed, "
       "energy and cooling under summer peak load",
    9: "school and university year starting with new AI policies, autumn "
       "launches, quarterly hardware results",
    10: "earnings season, year-end model releases, compliance deadlines "
        "arriving, safety reports published",
    11: "end-of-year launches, conference pre-prints, annual safety and "
        "transparency reporting",
    12: "year in review everywhere, December conferences, budgets and "
        "compute contracts signed for next year",
}


def co_teraz_w_reku(kiedy=None) -> str:
    """Rzeczy, ktorych czytelnik dotyka wlasnie teraz."""
    from datetime import datetime, timezone

    kiedy = kiedy or datetime.now(timezone.utc)
    return W_TYM_MIESIACU.get(kiedy.month, "")
