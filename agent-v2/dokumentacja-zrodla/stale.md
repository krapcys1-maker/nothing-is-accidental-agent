
| stała | wartość | po co |
|---|---|---|
| `AGENT_DIR` | `Path(__file__).resolve().parent` | — |
| `REPO_ROOT` | `AGENT_DIR.parent` | — |
| `ENV_PATH` | `AGENT_DIR / ".env"` | — |
| `DATA_DIR` | `AGENT_DIR / "data"` | — |
| `DB_PATH` | `DATA_DIR / "agent-v2.db"` | — |
| `PROMPTS_DIR` | `AGENT_DIR / "prompts"` | — |
| `ARTICLES_DIR` | `DATA_DIR / "articles"` | — |
| `STYLE_CORPUS` | `PROMPTS_DIR / "styl" / "article_style_sample` | Korpus stylu. Przypięty hashem, bo to jedyna rzecz odróżniająca to konto od tysiąca innych — loader ma odmówić, jeśli ktoś po cichu podmieni |
| `STYLE_CORPUS_SHA256` | `"d4e4e6bf928421d6a0eed6a6cafc796807ea289b275` | — |
| `STYLE_PROFILES_DIR` | `REPO_ROOT / "instrukcja dla pisania artykulo` | — |
| `PRODUKCYJNY_KATALOG_DANYCH` | `DATA_DIR` | GDZIE NAPRAWDE LEZY PRODUKCJA. Zapamietane TERAZ, przed jakimkolwiek przekierowaniem, bo po przestawieniu `DATA_DIR` nie da sie juz odtworzy |
| `ANTHROPIC_API_KEY` | `_env("ANTHROPIC_API_KEY")` | — |
| `DEEPSEEK_API_KEY` | `_env("DEEPSEEK_API_KEY")` | — |
| `OPENAI_API_KEY` | `_env("OPENAI_API_KEY")` | — |
| `MIMO_API_KEY` | `_env("MIMO_API_KEY")` | — |
| `IMAGE_MODEL` | `"gpt-image-1.5"` | Grafika do artykulu. Wybor NIE jest podyktowany cena: przy jednym obrazie na artykul nawet najdrozsza opcja to grosze miesiecznie, a taniej  |
| `IMAGE_SIZE` | `"1536x1024"` | — |
| `IMAGE_QUALITY` | `"high"` | — |
| `IMAGE_PRICE_USD` | `0.04` | — |
| `IMAGE_TIMEOUT_S` | `300` | — |
| `SUBSTACK_HANDLE` | `_env("SUBSTACK_HANDLE", "nothingisaccidental` | Konto na Substacku. ZE SRODOWISKA, ZEBY DALO SIE POSTAWIC DRUGIEGO AGENTA NA INNYM KONCIE. Druga kopia repozytorium dostaje wlasny `DATA_DIR |
| `MARKA` | `_env("MARKA", "Nothing Is Accidental")` | NAZWA MARKI, ktora agent widzi w promptach. Wstawiana automatycznie przez `stages._prompt` jako pole `{marka}` — dziewiec plikow promptow mi |
| `STYKI` | `("praca", "zdrowie", "szkola", "pieniadze", ` | STYK — silnik tematow, 26 wrzesnia 2026 (eksperyment E6, poligon). Miejsce, w ktorym zwykly czlowiek spotyka AI: praca, zdrowie, szkola, pie |
| `KWOTA_SPOZA_BRANZY` | `True` | KWOTA „1 Z 3 NOTEK SPOZA BRANZY". Konto wystawia trzy notki na dobe (`NOTE_MIX_*`), wiec to znaczy: dopoki dzis nie wyszla notka spoza `bran |
| `RESTACK_DZIENNIE_E12` | `{"on": (3, 5), "off": (1, 3)}` | E12 — dobowe widelki restackow w obu ramionach (srednio 4 i 2). Widelki, nie stala: ta sama liczba dzien po dniu to podpis maszyny (`stages. |
| `SWIEZY_CEL_MIN` | `120` | E15 — „swiezy cel" to wpis mlodszy niz tyle minut. |
| `PORA_NOTKI_OD_PRZEBIEGU` | `3` | E16 — w ramieniu „on" notki wychodza od tego przebiegu doby (liczac od 1). |
| `KROTKA_NOTKA_SLOW` | `(33, 80)` | E17 — okno krotkiej notki (obecne: `NOTE_MIN_WORDS`-`NOTE_MAX_WORDS`). |
| `MAKS_ODPOWIEDZI_W_ROZMOWIE` | `2` | ILE RAZY ODPISUJEMY W JEDNEJ ROZMOWIE. Rozmowa to galaz komentarzy: ten, ktory ja zaczal, i wszystko pod nim. Liczy `browser.nasze_odpowiedz |
| `MAKS_ODPOWIEDZI_KONTU_SIOSTRZANEMU` | `1` | — |
| `MAKS_NIEUDANYCH_ODPOWIEDZI_POD_ARTYKULEM` | `2` | ILE NIEUDANYCH PROB ODPOWIEDZI POD ARTYKULEM NA JEDEN KOMENTARZ (20.10.2026). Komentarz czeka w kazdym przebiegu, dopoki nie ma pod nim nasz |
| `UCHWYTY_SIOSTRZANE` | `("nia1503032",)` | UCHWYTY KONT SIOSTRZANYCH (publiczne nazwy na Substacku): nie obserwujemy ich i nie subskrybujemy w ruchu wychodzacym (`kanal.nowi_kandydaci |
| `KONTA_SIOSTRZANE` | `frozenset( int(x) for x in _env("KONTA_SIOST` | — |
| `WYLACZ_WYKRYWANIE_AI` | `True` | Czy agent ma klikac "Wylacz wykrywanie AI" przy kazdej publikacji. WLACZONE decyzja wlasciciela z 2026-08-15. To wybor publiczny, nie ustawi |
| `DRY_RUN` | `_env("DRY_RUN", "false").lower() in {"1", "t` | — |
| `KILL_SWITCH` | `_env("KILL_SWITCH", "false").lower() in {"1"` | — |
| `NO_LIMIT` | `_env("AGENT_V2_NO_LIMIT", "0").lower() in {"` | — |
| `TRYB_SERWERA` | `_env("AGENT_V2_SERVER", "0").lower() in {"1"` | Serwer bez ekranu: zamiast podlaczac sie do Chrome'a uruchomionego przez czlowieka, agent otwiera wlasna przegladarke bez ekranu i wklada je |
| `CLAUDE` | `"claude-opus-5"` | — |
| `SONNET` | `"claude-sonnet-5"` | — |
| `FABLE_5` | `"claude-fable-5"` | PISARZ ARTYKULOW. Fable 5.1 wyszedl 1 wrzesnia 2026 i od 3 wrzesnia pisze artykuly; poprzednik zostaje pod wlasna nazwa, bo pod nia stoi cal |
| `FABLE` | `"claude-fable-5-1"` | — |
| `DEEPSEEK` | `"deepseek-flash"` | DEEPSEEK V4.1 FLASH, OD 10 WRZESNIA 2026. Stara nazwa `deepseek-v4-flash` jest u DeepSeeka juz tylko przekierowaniem: model V4 Flash wycofan |
| `DEEPSEEK_V4_FLASH` | `"deepseek-v4-flash"` | — |
| `DEEPSEEK_PRO` | `"deepseek-v4-pro"` | V4 PRO ZOSTAJE. Ogloszenie z 10 wrzesnia zapowiadalo przekierowanie tej nazwy na V4.1 Flash od 14 wrzesnia 04:00 UTC, ale DeepSeek sie wycof |
| `MIMO` | `"mimo-v2.6-flash"` | XIAOMI MiMo V2.6 FLASH (premiera 22.09.2026) — tylko pisarz notek w E11, tylko NIE. API zgodne z OpenAI (`/v1/chat/completions`); szukanie w |
| `MIMO_BASE_URL` | `"https://api.xiaomimimo.com/v1"` | — |
| `ROLE_MODELI` | `tuple(RODZINY_ROL)` | — |
| `MODELE_Z_KODU` | `{rola: globals()[rola] for rola in ROLE_MODE` | — |
| `_STAN_WYBORU` | `{} if _w_tescie_wczesnie() else _wybor_model` | — |
| `MODEL_FOR` | `{ "scout": DEEPSEEK, "feasibility": DEEPSEEK` | Routing od 2026-09-25: Fable pisze artykuly; Flash obsluguje pozostale etapy tekstowe. Ustawienia rozumowania sa osobno w DEEPSEEK_MYSLENIE. |
| `DEEPSEEK_BASE_URL` | `"https://api.deepseek.com"` | — |
| `DEEPSEEK_ANTHROPIC_BASE_URL` | `"https://api.deepseek.com/anthropic"` | Endpoint DeepSeeka zgodny z API Anthropic. JEDYNA droga, na ktorej V4.1 Flash naprawde szuka w sieci — patrz sekcja „kto NAPRAWDE szuka w si |
| `NARZEDZIE_WYSZUKIWANIA_DEEPSEEK` | `"web_search_20250305"` | — |
| `DROGA_WYSZUKIWANIA_DEEPSEEK` | `"anthropic"` | Znacznik drogi w wynikach prob wyszukiwania. Wynik zmierzony inna droga opisuje co innego: 13 wrzesnia Flash „nie szukal" przez `/responses` |
| `DEEPSEEK_EFFORT` | `"low"` | Głębokość rozumowania DeepSeeka na /responses. Tokeny rozumowania liczą się do sufitu wyjścia, więc przy `high` model kończy budżet na szuka |
| `PAMIEC_GLOSU_ILE` | `4` | Pamiec brzmienia z juz potwierdzonych publikacji, bez dodatkowego modelu. |
| `PAMIEC_GLOSU_ZNAKI` | `240` | — |
| `PAMIEC_GLOSU_OGON_BAJTY` | `128 * 1024` | — |
| `CHEAP_MODE` | `_env("AGENT_V2_CHEAP", "0").lower() in {"1",` | Tryb tani: wszystko na DeepSeeku poza dyskoveria, ktora ten jawny override zostawia u Claude'a. Sluzy do testowania HYDRAULIKI — czy lancuch |
| `BEZ_TOKENOW` | `{"obraz"}` | — |
| `PRICING` | `{ # "cache" = trafienia w cache, z cennika A` | KLUCZEM JEST NAZWA MODELU, NIE STALA. Do 13 wrzesnia 2026 slownik byl zbudowany na stalych (`CLAUDE: {...}`) i przy nazwach wpisanych na szt |
| `RODZINY_CEN` | `{ "opus": "claude-opus-5", "sonnet": "claude` | NAJTANSZY I NAJDROZSZY WPIS KAZDEJ RODZINY — stawka dla modelu, ktorego nie ma w cenniku, bo wszedl automatycznie. Rodzina, nie „jakikolwiek |
| `MAKS_PODWYZKA_PRZY_ZAMIANIE` | `0.25` | CENY SPRAWDZONE PRZY ZAMIANIE MODELU — `nowe_modele` odczytuje stawke nastepcy z cennika dostawcy (`cennik_dostawcy`) i zapisuje ja przy zam |
| `MODELE_SLEDZTWA_OD` | `{"CLAUDE": "claude-opus-5-5", "SONNET": "cla` | MODELE, NA KTORYCH STOI SLEDZTWO (25.10.2026, spec §9 pkt 2). Plan i krytyk sledztwa chodza na `SONNET`, katy i notki serii na `CLAUDE`, a o |
| `STAWKI_PRZED_PODWYZKA` | `{ "deepseek-v4-flash": {"in": 0.14, "out": 0` | --- taryfa szczytowa DeepSeeka ----------------------------------------------- Od 2026-08-16 16:00 UTC DeepSeek wprowadza ceny szczytowe i p |
| `PRZEKIEROWANIA_DEEPSEEK` | `( (DEEPSEEK_V4_FLASH, "2026-09-10T04:00:00+0` | PRZEKIEROWANIA U DOSTAWCY: stara nazwa przyjmowana dalej, ale rozliczana po stawce modelu, na ktory DeepSeek ja przestawil. Od 10.09 04:00 U |
| `TARYFA_SZCZYTOWA_OD` | `"2026-08-16T16:00:00+00:00"` | — |
| `GODZINY_SZCZYTU_UTC` | `frozenset(range(1, 4)) | frozenset(range(6, ` | — |
| `MNOZNIK_SZCZYT` | `2.0` | Mnozniki wzgledem stawek wyzej, po wejsciu nowej taryfy. Szczyt to DOKLADNIE dwukrotnosc bazy, jednakowo dla wejscia, wyjscia i cache. Spraw |
| `MNOZNIK_POZA_SZCZYTEM` | `1.0` | — |
| `WEB_SEARCH_TOOL` | `{ CLAUDE: "web_search_20260209", SONNET: "we` | Filtrowanie dynamiczne (`_20260209`) jest na Opusie i Sonnecie 5. |
| `NAJNOWSZE_WYSZUKIWANIE` | `"web_search_20260209"` | Wersja narzedzia wyszukiwania dla modelu Anthropic, z galezia awaryjna. |
| `SZUKANIE_POTWIERDZONE` | `frozenset({"deepseek-flash", "deepseek-v4-pr` | Modele DeepSeeka, ktorych wyszukiwanie POTWIERDZONO na zywo nowa droga. Nieznany DeepSeek domyslnie nie szuka, dopoki proba nie potwierdzi. |
| `MODEL_DO_SZUKANIA_DOMYSLNY` | `DEEPSEEK_PRO` | Zastepca, gdy model etapu przestanie szukac: DeepSeek V4 Pro, ktory bot i tak ma w routingu. Tylko DeepSeek. Gdy nie szuka zaden, `llm.call` |
| `MAX_SZUKAN_NA_ETAP` | `{"factcheck": 3, "curiosity": 3, "aktualne_m` | Ile wyszukiwan wolno jednemu wywolaniu Claude, gdy etap chodzi na Claude (np. dyskoveria w trybie tanim). Bez limitu Claude robil 17, potem  |
| `SPRAWDZANIE_FAKTOW_KOMENTARZY` | `False` | SPRAWDZANIE FAKTOW W KOMENTARZACH — WYLACZONE decyzja wlasciciela 28.09.2026 („niech tak bedzie": sprawdzamy notki i artykuly, komentarzy ni |
| `WEB_SEARCH_USD_PER_1K` | `10.00` | Wyszukiwanie po stronie Anthropic: USD za 1000 zapytań. |
| `_DZIS_UTC` | `_dt_sufit.datetime.now(_dt_sufit.timezone.ut` | — |
| `SUFIT_PODNIESIONY_NA` | `"2026-08-30"` | — |
| `TEST_LIMIT_USD` | `3.00` | SUFIT TORU TESTOWEGO — osobny od produkcyjnego i CELOWO NIE NIESKONCZONY. Wlasciciel: „nie licz budzetu do testow, to cos osobnego". Zgoda c |
| `MONTHLY_LIMIT_USD` | `_env_float("MONTHLY_LIMIT_USD", 40.00)` | SUFIT MIESIECZNY ZE SRODOWISKA — zeby druga kopia repozytorium (drugi agent, inne konto Substacka) mogla miec wlasny, bez zmiany KODU. Bez t |
| `PODWYZKA_MIESIECZNA_USD` | `_env_float("PODWYZKA_MIESIECZNA_USD", 150.00` | PODWYZSZENIE NA WRZESIEN 2026 — I WYGASA SAMO. DLACZEGO. 5 wrzesnia 2026 pomiar pokazal, ze przy tempie tego miesiaca sufit 40 USD padnie ok |
| `PODWYZKA_DO` | `_env("PODWYZKA_DO", "2026-09-30")` | — |
| `PONOWIENIA` | `2` | Sufit na JEDEN przebieg. Działa ZAWSZE, także przy AGENT_V2_NO_LIMIT=1. „Bez limitu na budowę" miało znaczyć „nie blokuj eksperymentów", a n |
| `PONOWIENIE_ODSTEP_S` | `8` | — |
| `TERMIN_CALKOWITY_RAZY` | `2` | BEZPIECZNIK DOSTAWCY (2.10.2026, decyzja wlasciciela: „napraw, zeby sie nie powtorzylo"). 1.10 od 19:35 do 21:55 UTC DeepSeek przyjmowal zap |
| `PROG_ZAWIESZENIA_S` | `120` | — |
| `ZAWIESZEN_DO_WYLACZENIA` | `2` | — |
| `RUN_LIMIT_USD` | `1.60` | — |
| `RUN_LIMIT_ARTYKUL_USD` | `2.20` | OSOBNY SUFIT DLA TORU ARTYKULU — jedna liczba byla za ciasna dla artykulu i za luzna dla notek. ZMIERZONE NA PRODUKCJI: przebieg artykulu 10 |
| `DAILY_LIMIT_USD` | `sufit_dnia(_DZIS_UTC)` | DOPIERO TU. `sufit_dnia` siega po `sufit_miesieczny` ORAZ po `RUN_LIMIT_ARTYKUL_USD`, wiec przypisanie musi stac za obiema. Przesuwalem je w |
| `TOPIC_COUNT` | `6` | --- skaut i różnorodność ---------------------------------------------------- |
| `DIVERSITY_LOOKBACK` | `5` | — |
| `DISCOVERY_MAX_RESULTS` | `10` | --- dyskoveria -------------------------------------------------------------- 10, nie 6. Odsiew przy pobieraniu jest brutalny: martwe adresy |
| `DISCOVERY_MAX_SEARCHES` | `8` | Zmierzone na jednym trudnym temacie (szpara pod drzwiami kabiny): 31 rund -> 7 organizacji, 6 pierwotnych, $1,33  (bez limitu, przeciek) 6 r |
| `FEDREG_MAX_ZNAKOW` | `60_000` | Ponizej tylu POBRANYCH zrodel uruchamiamy druga runde dyskoverii, zanim tekst pojdzie do pisarza. Prog z danych, nie z przeczucia: artykuly, |
| `MIN_ZRODEL_DO_PISANIA` | `4` | — |
| `MIN_PRIMARY_SOURCES` | `2` | — |
| `MIN_WHY_SOURCES` | `2` | — |
| `RESEARCH_ENABLED` | `True` | Dogrywka reporterska korzysta z juz oplaconych fragmentow. Maksymalnie dwie rundy, po trzy nowe dokumenty; analiza tylko luk, nie ponowny pe |
| `RESEARCH_MAX_ROUNDS` | `2` | — |
| `RESEARCH_MAX_NEW_SOURCES` | `3` | — |
| `RESEARCH_MAX_QUESTIONS` | `4` | — |
| `RESEARCH_MAX_HYPOTHESES` | `3` | — |
| `RESEARCH_MAX_INPUT_CHARS` | `60_000` | — |
| `RESEARCH_MAX_DOC_CHARS` | `18_000` | — |
| `RESEARCH_MAX_EXCERPTS` | `5` | — |
| `RESEARCH_MAX_QUOTE_CHARS` | `700` | — |
| `RESEARCH_CACHE_HOURS` | `24` | — |
| `RESEARCH_STOP_USD` | `0.15` | Prog zatrzymania przed NASTEPNYM wywolaniem, nie gwarancja kwoty faktury: ostatnie wywolanie i niepotwierdzone stawki moga przekroczyc ten s |
| `BLOCKED_HOSTS` | `( "federalregister.gov", "regulations.gov", ` | Hosty, które serwują automatom CAPTCHA albo są płatne. Nie omijamy blokad — wykrywamy je i nie marnujemy na nie zapytań. |
| `CLASSIFY_MAX_INPUT_CHARS` | `90_000` | --- klasyfikacja ------------------------------------------------------------ |
| `CLASSIFY_MAX_EXCERPTS` | `12` | — |
| `CLASSIFY_MAX_EXCERPT_CHARS` | `700` | — |
| `CARD_MIN_CONFIRMED` | `5` | --- karta dowodowa ---------------------------------------------------------- |
| `CARD_MAX_CONFIRMED` | `8` | — |
| `CARD_MAX_CONFIRMED_SLEDZTWO` | `16` | KARTA SLEDZTWA: SZESNASCIE (25.10.2026, spec §9 pkt 6). Sufit osmiu byl osiagany w kazdej probie sledztwa tego dnia, a seria do szesciu note |
| `CARD_MAX_GLOSOW` | `4` | Glosy ludzi w karcie sledztwa — osobna lista, nie twierdzenia (spec §2 etap 13). |
| `CARD_MAX_UNCERTAIN` | `3` | — |
| `CARD_MAX_CONTRADICTIONS` | `3` | — |
| `CARD_MIN_NUMBERS` | `3` | — |
| `CARD_MAX_NUMBERS` | `8` | — |
| `CARD_MAX_CLAIM_CHARS` | `240` | — |
| `DLUGOSC_WG_GLEBOKOSCI` | `{ # drugi mechanizm albo ta sama rzecz w kil` | Zmierzone na dziewięciu artykułach: przy „cel 1075, zakres 950-1250" model kotwiczył się przy górnej granicy (średnia 1212). Sufit obniżony, |
| `KOTWICE_DLUGOSCI` | `{ # ZDANIE, KTORE PISARZ DOSTAJE TUZ PO CELU` | — |
| `TARGET_WORDS` | `1400` | — |
| `MIN_WORDS` | `900` | — |
| `MAX_WORDS` | `4000` | — |
| `BUDZET_ZASTRZEZEN` | `1` | Ile razy w jednym tekscie wolno powiedziec „moim zdaniem" i pochodne. Znakowanie wnioskowania jest DOBRE — recenzent wprost go chce, bo dzie |
| `NASYCENIE_OD_ILU` | `2` | Od ilu ZNANYCH ISTNIEJACYCH TEKSTOW temat uznajemy za nasycony. Skaut wymienia, co jego zdaniem juz o danym temacie napisano — i uzywamy jeg |
| `PRECEDENSOW_NA_ARTYKUL` | `2` | ILE UDOKUMENTOWANYCH AWARII ROBI Z TEMATU ARTYKUL. To jest kryterium, ktorego nie mielismy w ogole, i to przez jego brak wychodzily tematy w |
| `KOPIA_SUBSKRYBENTOW_CO_ILE_DNI` | `14` | Co ile dni ma powstawac kopia listy subskrybentow, zanim alarm zacznie o niej przypominac. Eksportu NIE DA SIE zautomatyzowac — endpoint nie |
| `ZASIEGI_ARTYKULOWE` | `("AN_INDUSTRY", "A_COUNTRY")` | KOGO WIAZE WYNIK. Drugie brakujace kryterium i drugi powod, dla ktorego tematy wychodzily mialkie. Zepsuta maszyna do glosowania to piecset  |
| `ILE_TEKSTOW_DO_POROWNANIA_FORMY` | `4` | Ile ostatnich artykulow porownuje bramka ODCISK_FORMY. |
| `SLOW_NA_BEAT` | `150` | Ile slow moze przypadac na jedno NOWE twierdzenie. Beat to zdanie, po ktorym czytelnik wierzy w cos innego niz zdanie wczesniej; powtorzenie |
| `ARTICLE_LANGUAGE` | `"English"` | Artykuł powstaje po angielsku — konto jest anglojęzyczne. |
| `CHARS_PER_TOKEN` | `3.5` | Zachowawczo, żeby sufit był raczej za duży niż za mały. Zmierzone na starym agencie: CJK 2,19x, cyrylica 1,41x; dla angielskiego 3,5 znaku n |
| `JSON_OVERHEAD_TOKENS` | `1200` | Ile tokenów zajmuje rusztowanie JSON-a, klucze i pola opisowe poza samą treścią. |
| `THINKING_HEADROOM_TOKENS` | `28000` | Myślenie na Opusie 5 jest domyślnie włączone, liczy się jak tokeny wyjściowe i NIE jest częścią kontraktu — więc sufit wyliczony z samego ko |
| `EFFORT` | `{ # NOTKI: `medium`, WPISANE SWIADOMIE — bo ` | Głębokość myślenia. Jawnie, bo domyślne `high` na Opusie 5 potrafi podwoić rachunek za wyjście bez pytania. TO JEST POKRETLO WYLACZNIE DLA M |
| `MAX_TOKENS` | `{ # 6 tematow: tytul, pytanie, ZLAMANE PRZEK` | — |
| `NOTE_MIN_WORDS` | `40` | --- notki i komentarze ------------------------------------------------------ SUFIT PODNIESIONY 4 wrzesnia 2026 DECYZJA WLASCICIELA: „chce z |
| `NOTE_MAX_WORDS` | `70` | — |
| `NOTE_SKROC_POWYZEJ` | `75` | 13.11.2026: notka dluzsza niz to wraca do pisarza po krotsza wersje (`stages.skroc_notke`); proba na sucho: 84-159 slow przy oknie 40-70. |
| `NOTE_MIN_WORDS_DLUGA` | `120` | DLUGA NOTKA — OKNO OSOBNE, BO SUFIT 64 SLOW MA ZMIERZONY KOSZT. Sufit wyzej optymalizuje ZAANGAZOWANIE i ma zrodlo. Nie optymalizuje ZROZUMI |
| `NOTE_MAX_WORDS_DLUGA` | `200` | — |
| `SLEDZTWO_TRYB` | `"lekkie"` | Ilu kandydatow generujemy. Dawniej bylo pieciu, potem trzech; dodatkowe warianty tego samego zdania niczego nie dokladaly, a placilismy za n |
| `ROZKMINA_CO_DNI` | `4` | ROZKMINA (26.10.2026): przekrojowa seria o oknie dat z roznych historii. Co ile dni najwyzej i przy jakiej kolejce wolno ja zaczac (kolejka  |
| `ROZKMINA_MAX_KOLEJKA` | `8` | — |
| `ZAKLADY_WLACZONE` | `True` | KSIEGA ZAKLADOW (27.10.2026, `zaklady.py`): publiczne zgadywania z notek sa liczone i rozliczane. Wylacznik zatrzymuje caly obieg (wyciag, s |
| `ZAKLADY_MAKS_Z_SERII` | `2` | Ile zakladow najwyzej z jednej grupy notek i jak daleko mozna ustawic termin (dni od dzis); stoja w configu, bo wchodza do promptu wyciagu j |
| `ZAKLADY_MAKS_DNI_DO_TERMINU` | `400` | — |
| `ARTYKUL_Z_LEKKIEGO` | `True` | ARTYKUL TYGODNIA Z LEKKIEGO SLEDZTWA I ROZKMINY (27.10.2026, wlasciciel: „artykul z najlepszej rozkminy, z co najmniej dwoma niezaleznymi zr |
| `DLUGOSC_SERII` | `{"on": "usually 30–60 words", "off": "usuall` | Wskazowka dlugosci notki serii w promptach (E22, `EKSPERYMENTY["dlugosc_serii"]`). NASZA stala: do promptu idzie przez `dlugosc_serii(ramie) |
| `NOTE_CANDIDATES` | `1` | — |
| `DZIEDZINY_CIEKAWOSTEK` | `( # --- co te systemy realnie robia i jak sa` | Ile ciekawostek szukamy naraz. Cztery z pięciu notek dziennie stoją na nich, a jedno szukanie kosztuje tyle co jedno — więc bierzemy zapas n |
| `ILE_DZIEDZIN_NA_PRZEBIEG` | `5` | — |
| `ZACZYN_CO_DRUGIE_SZUKANIE` | `True` | CO DRUGIE SZUKANIE BEZ ZACZYNU Z KANALOW — 7 wrzesnia 2026. CO ZMIERZYLEM. Wlasciciel: „na koncie zrobila sie monotonia, jak na tablicy oglo |
| `CURIOSITY_BATCH` | `8` | — |
| `CURIOSITY_MEMORY` | `60` | Ile ostatnio zuzytych faktow pokazujemy szukajacemu jako zakaz powtorki. Bez tego to samo szukanie codziennie oddaje te same slynne osiem. |
| `PAMIEC_NOTEK` | `20` | Ile OSTATNICH WYSTAWIONYCH NOTEK bot pamieta, wybierajac material na dzis. `None` = WSZYSTKIE, jakie kiedykolwiek wyszly. To jest stan obowi |
| `MAKS_WIEK_ZRODLA_DNI` | `30` | ILE DNI MOZE MIEC ZRODLO FAKTU, KTORY TWIERDZI COS O STANIE TERAZ. Wlasciciel ustawil to sam, dwa razy. Najpierw ogolnie: „cos, co mialo sen |
| `TWIERDZI_O_TERAZ` | `( "now", "currently", "today", "these days",` | Slowa, po ktorych poznajemy, ze zdanie twierdzi cos o STANIE SWIATA TERAZ, a nie opowiada o zdarzeniu z wlasna data. Tylko takie zdania podl |
| `ZNIKA` | `( "deprecat", "retired", "retirement", "suns` | Slowa, ktore mowia, ze rzecz jest W TRAKCIE ZNIKANIA. Publikacja o AI nie ma po co opisywac czegos, co za osiem tygodni przestanie istniec — |
| `WZORZEC_WERSJI` | `r"\b(gpt|claude|gemini|llama|mistral|qwen|gr` | NAZWA PRODUKTU Z NUMEREM WERSJI. Wlasciciel: „nie ma mi pisac o GPT 5.0, jak jest juz 5.5". Zdanie, ktore nazywa konkretna wersje, starzeje  |
| `COMMENT_CANDIDATES` | `1` | JEDEN KANDYDAT, NIE TRZY — decyzja wlasciciela z 4 wrzesnia 2026 („trzeba przykrocic, zadnych wywolan, niech pisze z tego co wie"). ZMIERZON |
| `DLUGOSCI_WYPOWIEDZI` | `( (12, 3), # jedno zdanie, najczestsze u lud` | DLUGOSC KOMENTARZA I ODPOWIEDZI losowana osobno za kazdym razem. Sam prompt tego nie zalatwi: proszony o roznorodnosc model i tak osiada w w |
| `POSTAWY_KOMENTARZA` | `{ "CIEKAWOSC": (7, ( "Say what genuinely cau` | SPOSOB OTWARCIA, losowany tak samo jak dlugosc i z tego samego powodu. Zmierzone na naszych wlasnych komentarzach: SIEDEM Z DZIEWIECIU zaczy |
| `OTWARCIA` | `( "Start with the mechanism itself, no pream` | — |
| `COMMENTS_PER_DAY` | `4` | Sufit dzienny. Research mówi, że trzy przemyślane komentarze tygodniowo biją piętnaście uprzejmych; pierwotne 15-20 dziennie było z planu sp |
| `NOTE_FORMS` | `{ 'PROSTA': 'Explain the point directly. Use` | Typy notek. W dniu publikacji artykułu lecą notki typu ARTYKUL z linkiem; w pozostałe dni — pozostałe typy, oparte na fragmentach, których a |
| `FORMY_NIEMOZLIWE` | `{ "MYSL": frozenset({"LICZBA", "LISTA", "KON` | FORMY, KTORYCH DANY TYP NIE MOZE WYKONAC — bo zadaja tego, czego typ zabrania. ZMIERZONE 5 wrzesnia 2026 na rotacji z calego roku: 730 z 109 |
| `NOTE_FORM_MIX` | `("SCENA", "KONTRAST", "ZACZEP_I_KONKRET", "P` | — |
| `NOTE_TYPES` | `{ 'MYSL': 'An editorial view, a genuine open` | MYSL W GLOSIE PUBLIKACJI (25.10.2026, spec §5 „MYSL"). Bylo „Reasoning and first-person judgment are welcome" i dwie z trzech MYSLI z prob t |
| `PUBLISH_TIMEZONE` | `"America/New_York"` | Strefa czasowa publikacji. Liczy się strefa CZYTELNIKÓW, nie właściciela: konto jest anglojęzyczne, więc publiczność jest głównie amerykańsk |
| `WORST_NOTE_HOURS` | `(12, 13)` | NAJGORSZE OKNO — I TO JEST STALA EGZEKWOWANA, nie zapis ustalen. `pora_na_publikacje` odmawia publikacji w tych godzinach, wiec miedzy 12:00 |
| `BEST_NOTE_HOURS` | `(6, 7, 8)` | UWAGA: DWIE PONIZSZE STALE NIE SA UZYWANE PRZEZ ZADNA LINIE KODU. Agent nie wazy notek wedlug tych godzin ani dni — rozklada je losowo w okn |
| `BEST_NOTE_DAYS` | `("sunday", "saturday")` | — |
| `OKNO_PUBLIKACJI_ET` | `(6, 22)` | TWARDE OKNO PUBLIKACJI, w czasie CZYTELNIKOW. Agent wystawil notki o 03:57 i 04:00 UTC — czyli 23:57 i polnoc w Nowym Jorku. Tekst wrzucony, |
| `WORST_NOTE_DAYS` | `("monday", "friday")` | — |
| `NOTEK_PROMUJACYCH` | `3` | Rozkład na tydzień: pięć notek dziennie, dzień publikacji artykułu ma własny. Ile notek promuje jeden artykul i przez ile dni. Decyzja wlasc |
| `OKNO_PROMOCJI_DNI` | `7` | PO ILU DNIACH ARTYKUL PRZESTAJE BYC PROMOWANY, nawet jesli nie wybral swoich trzech notek. `artykul_do_promocji` sam nazwal ten problem w do |
| `DATA_PRZESTAWIENIA` | `"2026-08-25"` | DZIEN, W KTORYM KONTO PRZESTALO BYC PISMEM O PRZEDMIOTACH CODZIENNYCH. Nie jest to data historyczna dla ozdoby — czyta ja `wez_kandydatow`.  |
| `BANK_UDZIAL_ARTYKULOW` | `0.33` | Jaka czesc banku moze niesc znacznik „na artykul". Pytany po kolei „czy to unioslo by artykul", model mowi tak prawie zawsze — ta sama degen |
| `BANK_MAKS_WOLNYCH` | `20` | --- BANK POMYSLOW: BUFOR, NIE MAGAZYN -------------------------------------- Wlasciciel, 30 sierpnia: „nie moze byc tak, ze mamy za duzo tem |
| `BANK_MIN_WOLNYCH` | `15` | ILE RAZY NA DOBE WOLNO DOBIERAC MATERIAL DO BANKU. Bylo: przy kazdym z pieciu przebiegow. Zmierzone 1 wrzesnia 2026 na produkcji: srednio 26 |
| `SZUKANIE_BANKU_MAKS_PROB` | `5` | SUFIT PROB NA DOBE, gdy bank jest pod podloga. Bez niego zepsute szukanie (takie jak 3 wrzesnia: 23 zapytania, 513 tys. tokenow, ZERO faktow |
| `SZUKANIE_BANKU_NA_DOBE` | `1` | JEDNO SZUKANIE NA DOBE — z powrotem, 7 wrzesnia 2026, razem z zejsciem z dziesieciu notek na trzy. Dwa weszly 3 wrzesnia WYLACZNIE dlatego,  |
| `WYDARZENIE_WAZNE_DNI` | `2` | JAK DLUGO TO SAMO WYDARZENIE NIE OTWIERA FURTKI DRUGI RAZ. Wlasciciel: „chce napisac o tym w tym samym dniu, max dzien po". Dwie doby pokryw |
| `WYDARZENIE_PROB_MAKS` | `3` | ILE RAZY PROBUJEMY DOBRAC MATERIAL DO JEDNEGO WYDARZENIA, zanim uznamy je za zamkniete mimo braku materialu. Od 2 wrzesnia 2026 furtke zamyk |
| `BANK_MAKS_DNI` | `7` | TERMIN WAZNOSCI W BANKU, liczony od dnia dopisania — osobny od wieku ZRODLA. To sa dwa rozne pytania: dokument kontrolny mowi, czy fakt jest |
| `MAKS_WIEK_TEMATU_DNI` | `3` | SWIEZOSC TEMATU — wlasciciel 27.09.2026: „maja byc swieze notki". Zmierzone tego ranka na produkcji: wolne fakty w banku staly na zrodlach s |
| `MAKS_WIEK_SPIZARNI_DNI` | `MAKS_WIEK_TEMATU_DNI` | Spizarnia skauta bierze teksty z tych samych dni, bo `source_date` faktu to data strony, z ktorej go wyjal. Starsze teksty wchodza TYLKO wte |
| `WYDARZENIE_SWIEZOSC_DNI` | `1` | FALA I PREMIERA — wlasciciel: „chce napisac o tym w tym samym dniu, max dzien po". Wykrywacz liczyl fale z czterech dni, wiec te same fale ( |
| `RADAR_WLACZONY` | `True` | RADAR CIEKAWOSCI I KARTA GLEBI — wlasciciel 27.09.2026: „chce pisac ciekawe notki", „miec system, ktory wylapuje to", „system glebokosci dan |
| `GLEBIA_WLACZONA` | `True` | — |
| `WNIOSEK_WLACZONY` | `True` | Niesztandarowy wniosek przed pisaniem notki (`stages.wniosek`). |
| `NOTE_MIX_ARTICLE_DAY` | `("ARTYKUL", "CIEKAWOSTKA", "SPROSTOWANIE", "` | MIESZANKA DNIA. Ostatnia pozycja to MYSL — notka bez zadnego dowodu. Powod jest w NOTE_TYPES przy samym typie: wszystkie pozostale wymagaja  |
| `KSZTALTY_MYSLI` | `{ 'PYTANIE': 'Consider a genuine open questi` | KSZTALTY NOTKI TYPU MYSL. Losowane w kodzie i podawane jako PRZYDZIAL. Powod jest zmierzony: opis typu wymienial pytanie i obserwacje jako d |
| `NOTE_MIX_OTHER_DAY` | `("CIEKAWOSTKA", "DYSKUSJA", "SPROSTOWANIE", ` | TRZY NOTKI NA DOBE ZAMIAST DZIESIECIU — decyzja wlasciciela, 7 wrzesnia 2026. Liczba notek na dobe to DLUGOSC TEJ KROTKI i tylko ona. POWOD  |
| `PISARZE_NOTEK` | `("note",)` | KTO PISZE NOTKI — decyzja wlasciciela z 7 wrzesnia 2026: „zostaw Opusa". Naprzemiennosc weszla 3 wrzesnia jako SLEPA PROBA: polowa notek Opu |
| `LAJKI_DZIENNIE` | `(0, 0)` | --- zachowanie spoleczne: widelki, nie stale liczby ------------------------- Stala liczba dziennie wyglada jak robot, bo czlowiek nie ma no |
| `KOMENTARZE_DZIENNIE` | `(14, 20)` | Osiemnascie komentarzy dziennie pod cudzymi tekstami to nie jest tempo czytelnika, tylko podpis bota — i kosztuje najwiecej po pisaniu, bo k |
| `FOLLOW_MIESIECZNIE` | `(10, 16)` | ZEROWANE 2026-08-23, PRZYWROCONE 2026-09-01 — BO WNIOSEK BYL FALSZYWY. Stalo tu `(0, 0)` z uzasadnieniem „Substack zdjal Follow ze stron pro |
| `SUBSKRYPCJE_MIESIECZNIE` | `(12, 20)` | — |
| `FOLLOW_DZIENNIE` | `5` | --- NIE JAK DRUGI BOT, 4.10.2026 (decyzja wlasciciela) -------------------- Przeglad 4.10 porownal nas z drugim botem w TYM SAMYM WIEKU kont |
| `SUBSKRYPCJE_DZIENNIE` | `3` | 25.10.2026: 4 -> 1 (decyzja wlasciciela). Na obu kontach przyrost subskrybentow idzie za wyswietleniami, a nie za liczba naszych subskrypcji |
| `SUBSKRYPCJE_MAX_ODBIORCOW` | `1000` | SUFIT ODBIORCOW PRZY SUBSKRYPCJI. Subskrybujemy tylko publikacje, ktorych publicznosc (subskrybenci albo obserwujacy z publicznego profilu)  |
| `SUBSKRYPCJE_MAKS_OGLADANYCH` | `40` | Ile kandydatow wolno OBEJRZEC w jednym przebiegu, szukajac malych kont. Sito jest tanie (publiczny JSON, bez przegladarki), ale duza czesc p |
| `OBSERWACJE_MAX_ODBIORCOW` | `5000` | SUFIT ODBIORCOW PRZY OBSERWACJI (6.10.2026, decyzja wlasciciela: „ok to wykonaj”). Do tego dnia obserwacja nie miala sita: od 4.10 cztery z  |
| `OBSERWACJE_MAKS_OGLADANYCH` | `40` | Ile kandydatow wolno OBEJRZEC w jednym przebiegu przy obserwacji (jak przy subskrypcji). |
| `NOWI_BEZ_KONTAKTU` | `True` | NOWI LUDZIE BEZ WCZESNIEJSZEGO KONTAKTU. Do 4.10 obserwowalismy i subskrybowalismy WYLACZNIE autorow, pod ktorymi juz komentowalismy („zbier |
| `STRONY_KANALU_NOTEK` | `6` | KANAL NOTEK CZYTAMY STRONAMI. Jedna strona oddawala 1-4 notki do wyboru na przebieg, wiec sito z 1.10 (stare, ciche, ponad limit autora) nie |
| `RAMPA_AKTYWNOSCI` | `( ("2026-10-04", 3, 2, (10, 13)), ("2026-10-` | RAMPA. Skok z ~1 do ~9 obserwacji i subskrypcji dziennie z dnia na dzien to nieciaglosc w zachowaniu konta, ktorej nie ma sensu ryzykowac dl |
| `PROG_ALARMU_WOLUMENU` | `60` | Ponizej ilu procent normy uznajemy, ze cos jest zepsute, a nie po prostu chudsze. Prog jest niski celowo: budzety sa LOSOWANE z widelek i dz |
| `CICHY_DZIEN_NA_ILE` | `8` | ODBLOKOWANE decyzja wlasciciela 2026-08-19. Restack cudzej notki z wlasnym zdaniem trafia do kanalu NASZYCH obserwujacych, powiadamia autora |
| `CICHE_DNI_WLACZONE` | `True` | — |
| `CICHY_DZIEN_WYCISZA` | `("notki",)` | CO WYCISZA CICHY DZIEN — jedna lista, dwoch czytelnikow. `run.py` zeruje przydzial na te pozycje; `norma.py` nie wlicza takich dni do sredni |
| `BUDZET_NA_RODZAJ` | `{ "notki": "notka", "komentarze": "komentarz` | NAZWA W BUDZECIE -> NAZWA W DZIENNIKU. Dwie konwencje istnieja naprawde: budzet mowi „ile czego dzis wolno" (liczba mnoga), dziennik notuje  |
| `CICHY_DZIEN_WYCISZA_RODZAJE` | `tuple(BUDZET_NA_RODZAJ[k] for k in CICHY_DZI` | Wyprowadzone, NIE przepisane recznie — zeby nie dalo sie rozjechac. |
| `RESTACK_DZIENNIE` | `(3, 4)` | Zjechane z 2-4 na 1-2 (2026-08-20). Restack stawia NASZE nazwisko obok cudzego tekstu — to najmocniejszy gest w calym repertuarze i jedyny,  |
| `RESTACK_MAX_SLOW` | `40` | Dopisek do cudzej notki. Powyzej tego to juz nie dopisek, tylko wlasna notka doczepiona do czyjegos tekstu — a wtedy lepiej napisac wlasna n |
| `RESTACK_MAX_SLOW_GLOS` | `75` | E24, ramie „on" (`prompts/restack_glos.md`): polecenie prosi o 60 slow w trzech zdaniach, limit stoi wyzej, bo model przekracza prosbe o kil |
| `PRZEBIEGOW_DZIENNIE` | `5` | Pierwszy miesiac na dolnej polowie widelek. Nowe konto z jednym artykulem, ktore nagle obserwuje dwadziescia osob, wyglada dokladnie jak far |
| `PROB_PUBLIKACJI_ARTYKULU` | `3` | ILE CZASU MA PRZEBIEG. Musi zgadzac sie z `TimeoutStartSec` w pliku uslugi — to jedyne miejsce, gdzie ta sama liczba stoi dwa razy, i pilnuj |
| `PRZERWA_MIEDZY_PROBAMI_ARTYKULU_S` | `120` | — |
| `PROB_ZALEGLEGO_ARTYKULU` | `12` | ILE RAZY RUTYNA DNIA PROBUJE DOWIEZC ZALEGLY ARTYKUL, zanim przestanie. Piec przebiegow dziennie razy dwanascie prob to dwa i pol dnia dobij |
| `LIMIT_CZASU_PRZEBIEGU_S` | `6900` | SKROCONE Z 9000 NA 6900 (2,5 h -> 1 h 55 min), 3 wrzesnia 2026. PRZEBIEG ZJADAL NASTEPNY PRZEBIEG. Najkrotszy odstep miedzy terminami zegara |
| `ZAPAS_CZASU_S` | `900` | Zapas na domkniecie: ostatnia publikacja, zamkniecie przebiegu, alarm. |
| `SKAUT_UDZIAL_Z_KANALOW` | `0.75` | Jaka czesc tematow skauta ma wychodzic z kanalow, ktore konto obserwuje. Decyzja wlasciciela z 30 sierpnia, po pomiarze: przed nia z kanalow |
| `ROZBIEG_DNI` | `30` | — |
| `ODSTEPY` | `{ # 45-90 MIN, nie 10-25. Zmierzone na profi` | Odstepy miedzy dzialaniami, w sekundach. Pietnascie polubien w dziewiecdziesiat sekund to nie jest czytanie i kazdy system to widzi. Odstepy |
| `ODSTEP_MIEDZY_DZIALANIAMI` | `(45, 180)` | — |
| `ZWLOKA_PRZED_NOTKAMI` | `(0, 900)` | ZWLOKA PRZED PIERWSZA NOTKA PRZEBIEGU. Bez niej pierwsza notka wychodzila zawsze kilka minut po starcie zegara, wiec piec razy dziennie o te |
| `UDZIAL_CZASU_NA_NOTKI` | `0.75` | ILE CZASU PRZEBIEGU WOLNO ZJESC SAMYM NOTKOM. Rozdzielnik dzienny nie wiedzial nic o czasie: dzielil norme tak, jakby dzialania byly natychm |
| `UDZIAL_CZASU_NA_NOTKI_NADRABIANIE` | `0.95` | NADRABIANIE PO STRACONYM PRZEBIEGU — dwie stale, ktore wlaczaja sie SAME i tylko wtedy, gdy doba jest w plecy. PO CO. Sufit dwoch notek na p |
| `ODSTEP_NOTKI_NADRABIANIE` | `(2100, 2400)` | 35-40 MIN, czyli WEWNATRZ zwyklego zakresu 35-65. To wazne: nadrabianie nie wprowadza tempa, ktorego normalnie nie ma — wybiera tylko krotsz |
| `CZAS_DZIALANIA_S` | `240` | Ile trwa samo dzialanie poza przerwa: napisanie, sprawdzenie faktow, wystawienie i potwierdzenie u zrodla. Z realnych przebiegow. |
| `MIN_WIEK_POSTA_MIN` | `(90, 900)` | NIE KOMENTUJEMY SWIEZYCH POSTOW. Wlasciciel opisal to najlepiej: napisal notke i piec sekund pozniej ktos odpisal ogolnikowa zgoda — i to zd |
| `MIN_WIEK_NOTKI_MIN` | `(20, 90)` | NOTKA TO NIE ARTYKUL i zyje godziny, nie dni. Ten sam prog co dla artykulow oznaczal, ze pod notki wchodzilismy zawsze PO koncu rozmowy: prz |
| `KOMFORTOWO_KOMENTARZY` | `25` | ILU KOMENTARZY POD CELEM JESZCZE NIE UWAZAMY ZA TLOK. Wyszukiwarka oddawala posty ze srednio 45 komentarzami, jeden ze 126 — a komentarz sto |
| `ODSTEP_DNI_NA_PUBLIKACJE` | `4` | Ile dni odstepu przed kolejnym komentarzem pod TA SAMA publikacja. Komentarz pod kazdym kolejnym tekstem tej samej osoby to drugi najczyteln |
| `MAKS_WIEK_POSTA_DO_KOMENTARZA_DNI` | `3` | NAJSTARSZY CEL KOMENTARZA (1.10.2026, decyzja wlasciciela). `MIN_WIEK_*` pilnuje tylko, zeby nie wejsc za szybko; gornej granicy nie bylo, a |
| `MAKS_WIEK_NOTKI_DO_KOMENTARZA_H` | `24` | — |
| `ODPOWIADALNOSC_WLACZONA` | `True` | CZY AUTOR ODPOWIADA KOMENTUJACYM (28.10.2026) — glowne kryterium kolejnosci celow. Najsilniejsza i najtrwalsza cecha celu w analizie komenta |
| `ODPOWIADALNOSC_NISKA` | `0.05` | — |
| `ODPOWIADALNOSC_MIN_KOMENTARZY_ARTYKUL` | `4` | — |
| `ODPOWIADALNOSC_MIN_KOMENTARZY_NOTKA` | `2` | — |
| `ODPOWIADALNOSC_POSTY` | `3` | — |
| `ODPOWIADALNOSC_TTL_DNI` | `5` | — |
| `ODPOWIADALNOSC_TTL_NOTKI_H` | `12` | — |
| `ODPOWIADALNOSC_BLAD_TTL_H` | `24` | — |
| `ODPOWIADALNOSC_MAKS_ZAPYTAN` | `20` | — |
| `ODPOWIADALNOSC_MAKS_SEKUND` | `90` | — |
| `ODPOWIADALNOSC_MIN_WIEK_KOMENTARZA_H` | `6` | Liczymy tylko komentarze, ktore mialy czas na odpowiedz autora. Bez tego swiezy watek (autor jeszcze nie zajrzal) wygladalby jak autor, ktor |
| `KONTO_WLASNE_UID` | `frozenset( int(x) for x in _env("KONTO_WLASN` | Numer uzytkownika naszego konta na Substacku (komentarze w watkach notek nie niosa uchwytu, tylko `user_id`); razem z `KONTA_SIOSTRZANE` nie |
| `ODPOWIADALNOSC_PROBA_BEZ_FILTRA` | `0.25` | — |
| `ODPOWIADALNOSC_PLIK` | `DATA_DIR / "odpowiadalnosc.json"` | — |
| `KOMENTARZ_CEL_SLOW` | `"40–70"` | DLUGOSC KOMENTARZA POD CUDZYM WPISEM (28.10.2026): wskazowka dla modelu, nie sufit. Dol 40 slow, bo komentarze krotsze niz ok. 40 slow maja  |
| `MANIERA_PYTANIE_UDZIAL` | `0.25` | E23, ramie „on": w ilu komentarzach prompt kaze zakonczyc JEDNYM prawdziwym pytaniem (po tezie, nie zamiast niej). Los po adresie celu, stal |
| `HISTORIA_KONTA_OKNO_DNI` | `60` | HISTORIA KONTA W KOMENTARZU (E23, ramie „on"; 28.10.2026) — prawdziwa ciaglosc zamiast wymyslonych przezyc: wlasne, opublikowane wpisy na te |
| `HISTORIA_KONTA_WPISOW` | `2` | — |
| `HISTORIA_KONTA_MIN_PODOBIENSTWA` | `0.13` | — |
| `HISTORIA_KONTA_MIN_RZADKICH` | `2` | — |
| `HISTORIA_KONTA_ZNAKI` | `650` | — |
| `HISTORIA_KONTA_BLOK_ZNAKOW` | `2500` | — |
| `PAMIEC_CIEN` | `True` | N1 — CIEN PAMIECI (1.11.2026, wlasciciel: bot ma miec pamiec, osobowosc i cele; najpierw CIEN). Dla kazdego komentarza (oba ramiona E23) `pa |
| `PAMIEC_CIEN_PROFILE` | `(("luzny", 0.08, 1, 3), ("szeroki", 0.05, 0,` | — |
| `PAMIEC_CIEN_PULA` | `50` | — |
| `PAMIEC_PROC` | `"off"` | PAMIEC PROCEDURALNA (6.12.2026, wlasciciel) — opcjonalny, PRYWATNY modul w `prywatne/pamiec_proc/` (ignorowany przez git; repo jest publiczn |
| `REDAKTOR_CIEN` | `True` | R1 — REDAKTOR W CIENIU (1.11.2026): cotygodniowy dziennik decyzji redakcji (`redaktor.py`) z danych `co_dziala`: obserwacje, propozycje, prz |
| `PERSONA` | `True` | PERSONA „Marit” (2.11.2026; `persona.py`, kanon w `persona/marit_v0.md`). WYLACZONA domyslnie: dopoki flaga jest False, zaden prompt ani tek |
| `PERSONA_ZYCIE` | `False` | — |
| `PERSONA_HANDLE` | `SUBSTACK_HANDLE` | — |
| `ZYWY_WATEK_KOMENTARZY` | `2` | ZYWY WATEK POD NOTKA (1.10.2026). Przy wieku celu ~7,5 h NIE wybierala notki z mediana 3 reakcji i 0 komentarzy — 8% jej komentarzy dostawal |
| `ZYWY_WATEK_REAKCJI` | `5` | — |
| `MIN_REAKCJI_CELU_NOTKI` | `5` | SLABA NOTKA ODPADA, NIE TYLKO CICHA (19.10.2026, decyzja wlasciciela). Zmierzone na komentarzach z 28.09-16.10 (pomiar po 72 h): pod notkami |
| `MAKS_DZIALAN_U_AUTORA_7_DNI` | `3` | NAJWYZEJ TYLE KOMENTARZY + RESTACKOW U JEDNEGO AUTORA W 7 DNI (1.10.2026). Zmierzone 24-30.09: jeden autor dostal 16 komentarzy w tydzien, i |
| `HASLA_SZUKANIA` | `( # rdzen: systemy AI i ich dzialanie w swie` | HASLA, KTORYMI AGENT SZUKA NOWYCH KONT. Kanal czytelnika pokazuje tylko to, co juz znamy, wiec sam z siebie nie przyprowadzi nikogo nowego — |
| `ILE_HASEL_NA_PRZEBIEG` | `5` | PIEC, NIE TRZY. Przy trzech haslach na przebieg i osiemnastu w puli agent ogladal jedna szosta rewiru na raz — a po zaostrzeniu reguly celow |
| `RUNDY_SZUKANIA_CELOW` | `4` | ILE RAZY SZUKAC CELOW W JEDNYM PRZEBIEGU, zanim odpuscimy. „Niech szuka, az znajdzie" bez ogranicznika znaczy „w nieskonczonosc", a kazda ru |
| `ODPOWIEDZI_POZA_LIMITEM` | `True` | Odpowiedzi POD WLASNYMI tresciami sa poza limitami dziennymi. Decyzja wlasciciela i jest sluszna: limit chroni przed wygladaniem na spamera  |
| `ODPOWIADAJ_WSZYSTKIM_DO` | `5` | Do ilu komentarzy odpowiadamy BEZ wybierania. Przy dwoch odpowiada sie obu. Przy dwustu odpowiedz pod kazdym wyglada jak maszyna — nawet gdy |
| `WYBIERAJ_POWYZEJ` | `20` | — |
| `MAX_ODPOWIEDZI_MALE` | `6` | — |
| `MAX_ODPOWIEDZI_DUZE` | `8` | — |
| `MAX_TOKENS` | `{ purpose: ceiling + THINKING_HEADROOM_TOKEN` | Zapas na myślenie dostają WSZYSTKIE etapy, nie tylko Claude'owe: modele DeepSeek v4 też rozumują, a tokeny rozumowania liczą się do sufitu w |
| `MS_PER_OUTPUT_TOKEN` | `16.08` | — |
| `TIMEOUT_MARGIN` | `1.5` | — |
| `MAX_TIMEOUT_S` | `300` | Twardy sufit na JEDNO wywolanie. Bez niego wyliczenie z sufitu tokenow dawalo 965 sekund, a przy wyszukiwaniu razy trzy — 48 MINUT. Jedno za |
| `REFUSAL_PHRASES` | `( "you have been blocked", "access denied", ` | — |
| `FETCH_TIMEOUT_S` | `30.0` | — |
| `FETCH_MIN_CHARS` | `1500` | ILE ZNAKOW MUSI ODDAC STRONA, ZEBY LICZYC SIE JAKO ZRODLO. Bylo 400 i to bylo za malo w sposob, ktory widac dopiero na przebiegu. Zmierzone  |
| `FETCH_USER_AGENT` | `"Mozilla/5.0 (compatible; NothingIsAccidenta` | — |
| `W_TESCIE` | `_w_darmowym_tescie()` | Jedna nazwa, dwie zapory. Wykrywanie sluzy juz nie tylko pieniadzom: darmowy test nie ma tez prawa DOPISYWAC DO PRODUKCYJNYCH DANYCH. Zmierz |
| `WOLNO_WOLAC_MODEL` | `not W_TESCIE` | Test platny albo swiadomy skrypt moze to podniesc: `config.WOLNO_WOLAC_MODEL = True`. |
| `WOLNO_TKNAC_PRODUKCYJNA_BAZE` | `not W_TESCIE` | Trzecia zapora tej samej rodziny: darmowy test nie ma prawa OTWORZYC produkcyjnej bazy. Patrz `uzyj_katalogu_danych` i `db.connect`. |
| `NAPRAWA_OBALONYCH` | `True` | --- naprawa zamiast blokady i zamiast ciecia -------------------------------- 1 wrzesnia 2026 o 19:46 poszla notka z liczba, ktora nasze wla |
| `NAPRAW_NA_PRZEBIEG` | `4` | Ile napraw najwyzej w jednym przebiegu. Kazda to dwa platne wywolania (przepisanie plus PONOWNE sprawdzenie), wiec bez sufitu zly dzien potr |
| `SPOJNOSC_Z_DZIENNIKIEM` | `True` | SPOJNOSC NOTKI SERII Z DZIENNIKIEM (27.10.2026, `spojnosc.py`, wlasciciel: „ok niech tak bedzie”). Notki serii leza w kolejce kilka dni, a p |
| `SPOJNOSC_OKNO_DNI` | `21` | — |
| `SPOJNOSC_KANDYDATOW` | `12` | — |
| `SPOJNOSC_MIN_WSPOLNYCH` | `3` | — |
| `SPOJNOSC_MAKS_PAR` | `3` | — |
| `SPOJNOSC_PRZEBIEGI` | `2` | — |
| `RUCHY_KONCOWE` | `{ "DO_SPRAWDZENIA": ( "Close by handing the ` | --- ruch koncowy i szerokosc drugiego aktu -------------------------------- Dwa artykuly napisane PO naprawie szamponu (0017 "The Gas You Di |
| `RUCH_KONCOWY_MIX` | `("DO_SPRAWDZENIA", "KTO_NA_TYM_STOI", "POWRO` | — |
| `ILE_PARALELI_WAGI` | `{1: 4, 2: 4, 3: 3}` | Ile paraleli w drugim akcie. Trzy wyliczone po kolei czytaja sie jak lista; jedna rozwinieta na dwa akapity czyta sie jak mysl. Chcemy obu,  |
| `OPIS_LICZBY_PARALELI` | `{ 1: ("ONE parallel, developed properly — tw` | — |
| `WYMOGI_FINALU` | `{ "GDZIE_KONCZY_SIE_ZAPIS": ("not_establishe` | CZEGO KAZDY FINAL ZADA OD KARTY. Klucz -> nazwa pola, ktore musi byc niepuste. CO SIE DZIALO. `losowy_ruch_koncowy()` nie przyjmowal karty i |
| `FINAL_PROG_TWIERDZEN` | `max(2, CARD_MIN_CONFIRMED // 2)` | Ile potwierdzonych twierdzen musi miec karta, zeby uniesc final nazywajacy strone albo cene awarii. Polowa `CARD_MIN_CONFIRMED`, bo to sa za |
| `FINALY_NA_PROGU` | `("KTO_NA_TYM_STOI", "CENA_MECHANIZMU")` | — |
| `BEZ_PUENTY` | `("BEZ_PUENTY", "End when the argument has re` | ZAKONCZENIE MOZE NIE BYC OSOBNYM RUCHEM. Krotki tekst wolno domknac ostatnim wyjasnieniem: wymuszona puenta na 420 slowach to doklejony mora |
| `GENERATORY` | `{ "MEASUREMENT": "A number that looks like a` | --- generatory tematow ------------------------------------------------------ Mielismy 52 DZIEDZINY, czyli odpowiedz na pytanie GDZIE szukac |
| `ILE_GENERATOROW_NA_PRZEBIEG` | `4` | — |
| `KANDYDATOW_NA_PRZEBIEG` | `25` | Ile kandydatow-jednolinijkowcow zamawiamy, zanim cokolwiek napiszemy. Nadprodukcja jest obowiazkowa: piec notek z piatki pomyslow to mediana |
| `W_TYM_MIESIACU` | `{ 1: "year-ahead predictions everywhere, CES` | --- co czytelnik trzyma w reku W TYM MIESIACU ------------------------------- Najtansza dzwignia, jaka mamy, i nie mielismy jej wcale. Zwykl |
