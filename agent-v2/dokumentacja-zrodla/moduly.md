
### `run.py` — rozdzielnik — ścieżka artykułu i ścieżka dnia

4046 wierszy, 48 funkcji na poziomie modułu, 2 klas

| funkcja | co robi |
|---|---|
| `_utf8_stdout()` *(wewn.)* | Konsola Windows domyślnie cp1252 i wywala się na polskich znakach. |
| `cached(stage, produce, use_cache)` | Zapisuje wynik etapu i oddaje go z dysku zamiast płacić drugi raz. |
| `odmow_publikacji_z_kopii(wyslij)` | Kopia testowa nie ma prawa nic opublikowac. Nigdy. |
| `zajmij_zamek()` | Nie pozwala dwóm przebiegom działać naraz. |
| `opis_celu(cel)` | Co wiedzielismy o celu w chwili pisania — do dziennika. |
| `_limit_autorow(kanal)` *(wewn.)* | `kanal.LimitAutorow` z dziennika — albo limit pusty, gdy atrapa go nie ma (jak `_ramie`). |
| `_sito_celow(kanal, cele, limit, notki)` *(wewn.)* | `kanal.odsiej_cele` — atrapa bez tej funkcji znaczy „bez sita". |
| `_zywe_najpierw(kanal, cele)` *(wewn.)* | `kanal.zywe_najpierw` — atrapa bez tej funkcji zostawia kolejnosc. |
| `_wedlug_odpowiadalnosci(kanal, cele, notki)` *(wewn.)* | `kanal.wedlug_odpowiadalnosci` — atrapa bez tej funkcji zostawia kolejnosc (i nie dotyka sieci). |
| `_persona_pomija(tekst)` *(wewn.)* | FILTR WEJSCIA PERSONY (`persona.pomin_cel`): True, gdy komentarz skierowany DO NAS pyta wprost o nature konta (bot/AI/czlowiek/eksperyment) |
| `_ramie_stale(nazwa, miejsce, dzien)` *(wewn.)* | `stages.ramie_stale` (bez daty w losowaniu) — a atrapa `stages` bez niej schodzi do zwyklego `_ramie`. |
| `_ramie(nazwa, miejsce, dzien)` *(wewn.)* | Ramie eksperymentu z `stages.ramie` — a atrapa `stages` bez tej funkcji |
| `przydzial_komentarzy(n, klucz, dzien)` | Ile miejsc na komentarz dostaje blok pod ARTYKULAMI, a ile pod NOTKAMI. |
| `uloz_wedlug_swiezosci(cele, klucz, dzien)` | E15 (`swiezosc_celu`): kolejnosc celow, kazdy z ramieniem w polu `_e15`. |
| `notki_w_porze(ile, zostalo_przebiegow, dzien)` | Ile notek wolno w TYM przebiegu wedlug pory doby — E16 (`pora_notki`). |
| `pamiec_do_celu(uchwyt, klucz, dzien)` | E21: pamiec rozmowcy dla tego celu i ramie eksperymentu `pamiec_rozmowcy`. |
| `pola_pamieci(e21)` | Pola dziennika E21: ile wczesniejszych rozmow i ile znakow pamieci poszlo. |
| `ramiona_komentarza(cel, pod, e14)` | Pola dziennika komentarza: rodzaj celu, ramiona E14/E15/E21, pamiec (E21). |
| `pola_maniery(cel)` | Pola dziennika E23 poza ramieniem: pytanie na koncu (tak/nie), ile wpisow historii, pamiec rozmowcy. |
| `zapisz_cisze(cel, pod, out, e14)` | Slad celu, pod ktorym NIE powstal komentarz (cisza modelu albo zapora) — z ramieniem E23. |
| `pola_odpowiadalnosci(cel)` | Pola dziennika: jak bardzo autor odpowiadal komentujacym, gdy wybieralismy cel (`odpowiadalnosc.py`). |
| `dane_maniery(cel, tekst_celu, dzien)` | E23 (`maniera_komentarza`): ramie celu i to, co ramie „on" dopisuje do wywolania `comment_on`. |
| `ramiona_odpowiedzi(c, e21)` | Pola dziennika odpowiedzi: uchwyt rozmowcy i E21. |
| `odpowiedz_zablokowana(c)` | Czy odpowiedz pod artykulem na ten komentarz juz `MAKS_NIEUDANYCH_...` razy nie wyszla. |
| `bez_powtorzonych_odpowiedzi(czekaja)` | Ta sama cudza odpowiedz moze przyjsc DWIEMA drogami — zostaje pierwsza. |
| `zostal_czas(na_co, potrzeba_s)` | Czy zdazymy jeszcze cokolwiek zrobic przed koncem czasu przebiegu. |
| `_pod_rzad_w_bloku(co, na_co)` *(wewn.)* | Ile porazek pod rzad naliczyl TEN blok, odkad sie zaczal. |
| `rytm(co, na_co, stan)` | Przerwa MIEDZY dwoma dzialaniami tego samego rodzaju. |
| `ile_notek_na_przebieg(udzial)` | Ile notek wchodzi w JEDEN przebieg — z liczb, nie z pamieci. |
| `zmiesci_sie(rodzaj, ile, udzial)` | Ile z zaplanowanych dzialan NAPRAWDE zmiesci sie w czasie przebiegu. |
| `ile_przebiegow_zostalo(conn)` | Ile przebiegow dnia jeszcze bedzie, wliczajac biezacy. |
| `_slug(tekst)` *(wewn.)* | Nazwa do porownywania: same litery i cyfry ASCII, malymi. |
| `_slug_hosta(host)` *(wewn.)* | Pierwszy czlon adresu jako slug: `www.ryanpuzycki.com` -> `ryanpuzycki`. |
| `_reakcje_z_dziennika()` *(wewn.)* | Jeden przebieg po dzienniku, dwie odpowiedzi o tych samych ludziach. |
| `kogo_juz_dotknelismy()` | Slugi nazw ludzi, ktorzy zareagowali na NASZA tresc — z dziennika. |
| `nasi_czytelnicy()` | Uchwyty ludzi, ktorzy JUZ nas czytaja — z `czytelnicy.jsonl`. Tylko odczyt. |
| `reagujacy_jako_cele()` | Ludzie, ktorzy zareagowali na nasza tresc, jako CELE WPROST. Zero sieci. |
| `_przeplot(pierwsza, druga)` *(wewn.)* | Na przemian z dwoch list; gdy jedna sie konczy, druga idzie dalej. |
| `cele_wedlug_pierwszenstwa(historia)` | Hosty do zaczepienia, w kolejnosci pierwszenstwa. Zero sieci. |
| `powod_pustej_puli(rachunek)` | Zdanie do dziennika, gdy po odsianiu nie zostal nikt. |
| `znane_za_duze()` | Uchwyty, ktore JUZ ZMIERZYLISMY jako za duze (4.10.2026). Z dziennika, bez sieci. |
| `kogo_juz_subskrybujemy()` | Uchwyty, na ktore subskrypcja NIE MA JUZ CO wysylac. Z dziennika, bez sieci. |
| `czy_juz_subskrybujemy(host, zamkniete, pamiec)` | Czy ten HOST wskazuje konto, na ktore nie ma juz po co wchodzic. |
| `dzien(conn, run_id, wyslij, poza_oknem)` | Jeden dzień pracy konta: notki, komentarze, odpowiedzi, polubienia. |
| `_sygnal_ma_zostawic_slad()` *(wewn.)* | Zamienia SIGTERM na wyjatek, zeby przebieg zdazyl sie zapisac. |
| `main()` | — |
| `_done(conn, run_id, stage)` *(wewn.)* | — |
| `_summary(conn, run_id)` *(wewn.)* | — |

### `stages.py` — wszystkie etapy myślowe; nie dotyka przeglądarki

13237 wierszy, 246 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_na_kanal(nazwa)` *(wewn.)* | Wszystko, co ta funkcja zaplaci, ksieguje sie na kanal `nazwa`. |
| `_prompt(name, **fields)` *(wewn.)* | Render a task prompt and prepend the shared public voice once. |
| `_katy_serii_opis()` *(wewn.)* | Tabela katow dla serii lekkiej — NASZ tekst (stala `sledztwo.KATY`), bez argumentow. |
| `prompt_serii_lekkiej(tytul, fakty, nieustalone, ostatnie, typ, n_max, ramie_dlugosci)` | Prompt serii lekkiej (`sledztwo.seria_lekka`). Naglowek historii, fakty, nieustalone i ostatnie |
| `prompt_rozkminy(pozycje)` | Prompt wyboru okna katalizatorow (`sledztwo.rozkmina_historia`). Naglowki z kanalow to CUDZA tresc |
| `prompt_dokumentow_lekkich(tytul, pytanie, zrodla)` | Prompt nazywania dokumentow pierwotnych w lekkim torze. Naglowek, pytanie i wycinki zrodel to |
| `prompt_redakcji_serii(notki)` | Prompt redaktora serii lekkiej (`sledztwo._bez_powtorek`). Notki to tekst napisany z cudzych |
| `prompt_tezy_artykulu(mysli, fakty, nieustalone)` | Prompt wyboru tezy artykulu tygodnia (`sledztwo.teza_artykulu`). Fakty, nasze notatki z cudzych faktow i |
| `prompt_zakladow_wyciag(notki)` | Prompt wyciagu zakladow z opublikowanych notek (`zaklady.wyciagnij`). Notki to tekst napisany z cudzych |
| `prompt_zakladu_sprawdzenia(zaklad, obali, opublikowano, od, do)` | Prompt sprawdzenia zakladu wyszukiwarka (`zaklady.sprawdz`). Tresc zakladu i daty pochodza z odpowiedzi |
| `prompt_zakladu_notki(zaklad, wynik, dowod, opublikowano, sprawdzono)` | Prompt notki rozliczajacej zaklad (`zaklady.napisz_rozliczenie`). Zaklad, wynik i dowod to tresc |
| `pamiec_glosu(prompt)` | Kilka potwierdzonych wypowiedzi do unikania powtorek, bez wywolan API. |
| `_juz_w_domu(ile_banku, ile_notek)` *(wewn.)* | Co juz mamy poza artykulami: fakty czekajace w banku i wydane notki. |
| `recent_angles(conn, limit)` | Ostatnie kąty redakcyjne — wejście do reguły różnorodności. |
| `tematy_do_porownania(conn, limit)` | Poprzednie artykuly w postaci NADAJACEJ SIE DO POROWNANIA. |
| `review(conn, run_id, card, draft)` | Etap 8 — recenzja: rozliczenie kazdego zdania (DeepSeek V4 Pro). |
| `ocen_forme(conn, run_id, draft)` | Obserwacja formy: beaty, eskalacja, moment przyłapania, znajomość otwarcia. |
| `ostatnie_uwagi(ile)` | Co zarzucono OSTATNIM artykulom — do promptu pisarza. |
| `poprzednie_teksty(ile, pomin_tresc)` | Treści kilku ostatnich artykułów — materiał dla bramki ODCISK_FORMY. |
| `_nazwa_zrodla(conn, url)` *(wewn.)* | Nazwa źródła zamiast gołego adresu. |
| `save(conn, run_id, topic, card, draft, status, blocked_by, notes)` | Etap 9 — zapis. Artykuł do szuflady: baza + plik .md. |
| `karta_dla_pisarza(card, teraz)` | Karta bez zastrzezenia, ktorego nie wolno opublikowac. |
| `wstaw_date_zrodel(tekst, card)` | Stopka z data zrodel pisana PRZEZ KOD, nie przez model. |
| `write(conn, run_id, card, glebokosc)` | Etap 7 — artykuł (Claude). To jest produkt. |
| `_ile_reakcji(k)` *(wewn.)* | „(reakcji: N)" TYLKO wtedy, gdy zrodlo to pole w ogole wypelnia. |
| `_po_rowno_ze_zrodel(komentarze, ile)` *(wewn.)* | Wycinek listy, ktory NIE MOZE zaglodzic zadnego miejsca rozmowy. |
| `wybierz_do_odpowiedzi(conn, run_id, komentarze)` | Komu odpisac, gdy komentarzy jest wiecej niz kilka. |
| `widelki_odpowiedzi(slow_czytelnika)` | (dol, gora) dlugosci odpowiedzi w slowach — w skali tego, co napisal czytelnik. |
| `reply_to(conn, run_id, comment, evidence)` | Odpowiedź na komentarz pod własną treścią — do szuflady. |
| `plan_tygodnia(dzien_artykulu)` | Harmonogram tygodnia: co i kiedy wychodzi. |
| `grafika(conn, run_id, draft, sciezka_artykulu)` | Nagłówek graficzny artykułu. |
| `_wiek_konta_w_dniach(conn)` *(wewn.)* | Ile dni działa to konto — liczone od pierwszego przebiegu w bazie. |
| `budzet_dnia(conn)` | Ile czego agent może dziś zrobić — losowane z widełek, nie stałe. |
| `widelki_restackow(dzien)` | Dobowe widelki restackow: z ramienia E12, a poza eksperymentem zwykle. |
| `_zapisz_budzet_dnia(dzien, budzet, rozbieg)` *(wewn.)* | Zapisuje, ile agent SOBIE ZALOZYL na ten dzien. |
| `sesje_dnia()` | Rozkłada dzień na kilka posiedzeń zamiast jednego ciągu. |
| `zakres_odstepu(co)` | Jaka przerwa OBOWIAZUJE teraz dla tego rodzaju dzialania. |
| `losuj_odstep(co)` | Losuje przerwę, ale jej NIE odsypia. |
| `odczekaj(co, ile)` | Przerwa po działaniu, dobrana do tego, ile ono zajmuje CZLOWIEKOWI. |
| `_klucz_faktu(tekst)` *(wewn.)* | Odcisk faktu odporny na przestawienie słów i inną liczbę w tym samym zdaniu. |
| `tekst_faktu(x)` | Fakt bywa slownikiem (`{"fact": ..., "url": ...}`), a bywa samym zdaniem. |
| `wczytaj_zuzyte()` | — |
| `zapisz_zuzyte(nowe)` | Pamięć zużytych ciekawostek — poza bazą, bo budżet to cztery tabele. |
| `wybierz_cele(conn, run_id, posty)` | Które posty z kanału zasługują na komentarz. |
| `zamowienia_z_banku(ile)` | Czego bank kazal doszukac — jako lista dla nastepnego szukania. |
| `zaczyn_z_kanalow(ile)` | Tematy, o ktorych mowi sie w tym tygodniu — do promptu, nie do cytowania. |
| `_historia_wersji()` *(wewn.)* | Nasza wlasna historia dla pamieci wersji: (tekst, data, tylko_z_rodzina). |
| `_rdzen_wydarzenia(w)` *(wewn.)* | Klucz zdarzenia: posortowane slowa rdzenia, zeby ta sama premiera |
| `_nowe_wydarzenia(wydarzenia)` *(wewn.)* | Ktore z tych zdarzen sa NOWE — czyli nie dobieralismy juz o nich materialu. |
| `faktow_o_wydarzeniu(wydarzenie, fakty)` | Ile z tych faktow dotyczy TEGO wydarzenia. |
| `_zapamietaj_wydarzenia(nowe, znane, fakty)` *(wewn.)* | Zapisuje, ze o tych zdarzeniach material JUZ WROCIL. |
| `_wolnych_w_banku()` *(wewn.)* | Ile tematow NAPRAWDE da sie dzis wziac do pisania. |
| `_faktow_dopisanych_dzis()` *(wewn.)* | Ile faktow NAPRAWDE wpadlo dzis do banku. Zdobycz, nie proba. |
| `_ile_prob_wolno_dzis()` *(wewn.)* | Ile RAZY wolno dzis siegnac po nowy material. |
| `_przebiegi_z_bankiem_dzis(conn)` *(wewn.)* | Ile PRZEBIEGOW dobieralo dzis material do banku. |
| `_polecenie_premiery(wydarzenia, ile)` *(wewn.)* | Polecenie o premierze do promptu ciekawostek — albo PUSTY NAPIS. |
| `znajdz_ciekawostki(conn, run_id, ile, dla_artykulu)` | Materiał na notki w dni bez artykułu. |
| `kuplet_korygujacy(tekst)` | Czy tekst uzywa ruchu „nie X. Y." — zaprzeczenie, potem poprawka. |
| `zdania_z_tikiem(tekst)` | TE SAME trzy postacie tiku, ale oddane jako ZDANIA, nie jako „tak/nie". |
| `ostatnie_otwarcia(rodzaj, ile)` | Pierwsze slowa ostatnich notek — zeby kolejna nie zaczela sie tak samo. |
| `ostatnie_zakonczenia(rodzaj, ile)` | Ostatnie zdania ostatnich notek — zeby kolejna nie konczyla sie tak samo. |
| `rozbior(conn, run_id, evidence)` | Przepytanie materialu, ZANIM powstanie notka. |
| `_wersja_kodu()` *(wewn.)* | Skrot commita, z ktorego dziala przebieg — albo pusto, gdy gita nie ma. |
| `ramie(nazwa, miejsce, dzien, staly_los)` | Ramie notki w eksperymencie przeplatanym: "on", "off" albo "" (nie trwa). |
| `wniosek(conn, run_id, evidence)` | NIESZTANDAROWY WNIOSEK przed pisaniem — albo `{}`, gdy go nie ma. |
| `wiek_zrodla_w_dniach(data_zrodla, teraz)` | Ile dni ma zrodlo. None, gdy daty nie da sie odczytac. |
| `nazywa_wersje(tekst)` | Czy zdanie nazywa konkretna wersje produktu. Zwraca ja albo pusty napis. |
| `swiezosc_karty(card, teraz)` | Ile lat ma material, na ktorym stanie artykul. Zwraca uwagi, nie werdykt. |
| `swiezosc_faktu(fakt, teraz)` | Czy ten fakt nadaje sie do wystawienia DZISIAJ. |
| `ostatnie_notki(ile)` | TRESCI ostatnich wystawionych notek — zeby nie napisac drugi raz tego samego. |
| `_notki_z_dziennika(kawalek)` *(wewn.)* | Teksty UDANYCH notek z podanego kawalka dziennika, w kolejnosci zapisu. |
| `_sygnatura_rdzeni()` *(wewn.)* | Odcisk SPOSOBU liczenia rdzeni, nie tresci. |
| `_wczytaj_skrot_notek()` *(wewn.)* | Skrot z dysku albo pusty. Uszkodzony plik to pusty skrot, nie awaria. |
| `pamiec_wystawionych()` | Odciski WSZYSTKICH wystawionych notek. Pamiec nie ma konca. |
| `_przytnij_pamiec(odciski)` *(wewn.)* | Zamienia odciski na zbiory i honoruje `config.PAMIEC_NOTEK`. |
| `_zapisz_skrot_notek(odciski, bajtow, glowa, glowa_bajtow, sygnatura)` *(wewn.)* | Zapisuje skrot. NIGDY nie przerywa dnia. |
| `_opis_typu(note_type)` *(wewn.)* | Opis typu, a przy MYSLI takze PRZYDZIELONY ksztalt. |
| `otwiera_sporem(tekst)` | Zdanie, ktorym notka wchodzi w spor nieznany czytelnikowi. Puste, gdy go nie ma. |
| `terminy_insiderskie(tekst)` | Slowa, przy ktorych zwykly czytelnik sie zatrzymuje. Bez powtorzen. |
| `hak_bez_zaczepu(tekst)` | Otwarcie jednym slowem, ktorego nastepne zdanie nie wiaze. Puste, gdy wiaze. |
| `odeslanie_donikad(tekst)` | Odeslanie w PIERWSZYM zdaniu do badania, ktorego czytelnik nie widzial. |
| `konczy_ocena_materialu(tekst)` | Fraza, ktora OSTATNIE zdanie notki ocenia material („I'd want…"), albo pusto. |
| `za_duzo_zargonu(tekst)` | Terminy insiderskie, gdy jest ich wiecej, niz notka udzwignie. Inaczej pusto. |
| `dopnij_pytanie(notka, pytanie)` | E18: notka konczy sie pytaniem — gdy model go nie postawil, dopina je KOD. |
| `z_krotka_notka(prompt, dol, gora)` | Prompt notki z poleceniem krotkiej notki (E17, ramie „on"). |
| `skroc_notke(conn, run_id, etap, tekst, dol, gora, druga_proba)` | Krotsza wersja notki od tego samego pisarza albo None (gdy nie wyszla krotsza i nie krotsza niz `dol`). |
| `w_trzy_wiersze(tekst)` | E25: notka formy TRZY_WIERSZE dostaje podzial na wiersze KODEM (16.11.2026). |
| `z_dlugoscia(prompt, dol, gora)` | Prompt notki z dlugoscia podana wprost (poza ramieniem „on" E17). |
| `zakonczenia_brakiem(ile)` | Ostatnie zdania tych z `ile` ostatnich notek, ktore koncza sie brakiem. |
| `_slowa_tresci(tekst)` *(wewn.)* | — |
| `_ostatni_czlon(tekst)` *(wewn.)* | Ostatni czlon ostatniego zdania (po przecinku, dwukropku, sredniku, myslniku). |
| `przenies_zastrzezenie(conn, run_id, etap, tekst)` | Notka z zastrzezeniem przeniesionym przed koniec — albo pusto, gdy sie nie da. |
| `zapowiedzi_artykulu(link, ile)` | Nasze notki, ktore juz promowaly ten artykul — po adresie w tresci. |
| `powtorzenie(tekst, wzorce, n)` | Jaka czesc n-slowowych ciagow tekstu stoi juz w ktoryms ze wzorcow (0-1). |
| `z_pytaniem_na_koncu(prompt)` | Prompt notki z poleceniem zakonczenia pytaniem (E18, ramie „on"). |
| `pierwsze_zdanie_tekstu(tekst)` | Pierwsze zdanie notki (do logu i do porownan). |
| `_tor_produkcji(conn, run_id)` *(wewn.)* | Czy przebieg jest produkcyjny (do zapisow stanu kolejki): tryb `produkcja` i brak |
| `zachowuje_pierwsze_zdanie(tekst, linia)` | Czy notka zaczyna sie od zdania `linia` — po normalizacji, z dowolnym |
| `pierwsza_osoba(tekst)` | Slowa pierwszej osoby liczby pojedynczej POZA CYTATAMI (spec §5 „MYSL"). |
| `_slowa_nazwy(klucz)` *(wewn.)* | Slowa klucza serii, ktore cos nazywaja: z wielka litera albo z cyfra, od 3 znakow. |
| `nazwy_serii_w_tekscie(tekst, klucze)` | Klucze serii, ktorych nazwa pada w tekscie (bez wielkosci liter). |
| `bramka_mysli(tekst, klucze)` | Reguly MYSL sprawdzane kodem (spec §5 „MYSL", §9 pkt 8). Pusta lista = OK. |
| `_podobne_zdanie(zdanie, tekst)` *(wewn.)* | Czy zdanie wskazane przez sprawdzajacego naprawde stoi w notce. |
| `_zdanie_wnosi_fakt(zdanie, twierdzenia)` *(wewn.)* | Czy zgloszone przez sprawdzajacego zdanie wnosi TWARDY fakt spoza twierdzen kata: |
| `wiernosc_notki(conn, run_id, tekst, twierdzenia)` | Czy notka serii mowi to samo, co twierdzenia, na ktorych stoi (spec §6 „Verification chain" 6). |
| `_problemy_bramki(conn, run_id, tekst, bramka, twierdzenia_kata, data)` *(wewn.)* | Najpierw darmowe reguly kodu; wiernosc (platna) tylko dla tekstu, ktory je przeszedl. |
| `_przez_bramke_notki(conn, run_id, etap, prompt, data, bramka, twierdzenia_kata, wariant)` *(wewn.)* | Notka po regulach: przeszla, przeszla po JEDNEJ poprawce, albo `bramka_odrzucila`. |
| `note(conn, run_id, note_type, evidence, link, note_form, etap, seria, wariant, bramka, twierdzenia_kata, bez_rozbioru, pierwsze_zdanie, gotowy_tekst, sprawdz_spojnosc)` | Jedna notka danego typu i danej FORMY — do szuflady. |
| `_host_adresu(url)` *(wewn.)* | — |
| `_adres_bez_ogona(url)` *(wewn.)* | — |
| `styk_ze_zrodla(fakt, tresci)` | (styk, skad): `skad` to `adres`, `host`, `rejestr` albo `brak`. |
| `radar_ze_zrodla(fakt, tresci)` | Miejsce historii w radarze (1 = najciekawsza) dla tekstu spizarni, z ktorego |
| `styk_faktu(fakt)` | Styk zapisany w banku; wpisy sprzed silnika tematow sa `branza`. |
| `dzis_notka_spoza_branzy()` | Czy dzis wyszla juz notka na fakcie spoza branzy — z DZIENNIKA. |
| `styki_w_banku(dni)` | Styki faktow dopisanych do banku w ostatnich `dni` dniach. |
| `_pola_ksztaltu(ksztalt, pomin)` *(wewn.)* | Nazwy pol z kontraktu na odpowiedz, bez klucza opakowujacego. |
| `zakwestionuj_promocje(url, powod)` | Artykul, ktorego notka promujaca odpadla na sprawdzeniu faktow. |
| `zapamietaj_niewystawiony(sciezka, powod)` | Zapisuje, ze gotowy artykul lezy na dysku i nie poszedl w swiat. |
| `niewystawiony_artykul()` | Artykul czekajacy na ponowna probe, albo None. NIGDY nie rzuca. |
| `odnotuj_probe_artykulu(powod)` | Podbija licznik prob i oddaje nowa wartosc. Zero, gdy znacznika nie ma. |
| `zapomnij_niewystawiony()` | Tekst jest publiczny — znacznik znika. |
| `zapisz_do_promocji(url, tytul, tekst)` | Zapisuje opublikowany artykul do promowania przez kolejne dni. |
| `wczytaj_promocje()` | — |
| `artykul_do_promocji()` | Artykul, ktory dzis czeka na notke promujaca — najwyzej JEDNA na dobe. |
| `odhacz_promocje(url, tekst)` | Odnotowuje, ze artykul dostal dzis swoja notke promujaca — I CO W NIEJ BYLO. |
| `_slowa(tekst)` *(wewn.)* | Znaczace slowa tekstu, obciete do rdzenia. |
| `_zderzenie(x, y, min_wspolnych, prog)` *(wewn.)* | To samo pytanie co `_o_tym_samym`, ale na GOTOWYCH rdzeniach. |
| `nazwy_wlasne(tekst, z_niepewnymi)` | Nazwy wlasne i identyfikatory z tekstu, sprowadzone do jednej postaci. |
| `wspolna_nazwa(a, b, korpus, maks_czestosc, korpus_zrodel)` | Nazwa wlasna, ktora wystepuje w OBU tekstach i jest rzadka w korpusie. |
| `_o_tym_samym(a, b, min_wspolnych, prog)` *(wewn.)* | Czy dwa teksty mowia o tej samej rzeczy. |
| `teksty_ostatnich_notek(ile)` | Tresci ostatnich notek — do porownania po NAZWACH WLASNYCH. |
| `_fakt_do_pisarza(fakt)` *(wewn.)* | Wpis banku obciety do tego, co jest dowodem. |
| `_host_faktu(fakt)` *(wewn.)* | Host zrodla, bez `www.` — do pilnowania ROZNORODNOSCI ZRODEL. |
| `_tematy_zrodel()` *(wewn.)* | Tematy z korpusu kanalow — drugi mianownik dla rzadkosci nazw. |
| `wybierz_material(zapas, unikaj, wczesniej, teksty, korpus_zrodel, conn, run_id, kwota)` | Bierze fakt, ktory NIE jest o tym samym, co juz dzis wystawiamy. |
| `_z_sledztwa(nazwa, *argumenty)` *(wewn.)* | `sledztwo.<nazwa>(*argumenty)`; brak funkcji albo awaria = `domyslnie` z linia w logu. |
| `material_mysli()` | (material MYSL, klucze biezacej serii) — spec §5 „MYSL", §9 pkt 8. |
| `etap_notki_serii(p)` | Cel pisarza notki serii (D1): prowadzacy i analiza -> `notka_przeslania`, |
| `_sprawdz_notke_sledztwa(tekst, fakty, kontekst)` *(wewn.)* | — |
| `kontekst_notki_serii(p, material)` | Wszystko, czego `note` potrzebuje do notki serii: zdanie po bramce, twierdzenia |
| `notki_dnia(conn, run_id, dzien_artykulu, karta, ciekawostki, link_artykulu, ile, od)` | Do pieciu notek z dziennego planu, kazda z innego materialu. |
| `ocen_restack(conn, run_id, notka)` | Czy podac te notke dalej i z jakim zdaniem. |
| `_podloga_z_pamieci(tekst)` *(wewn.)* | Dwie podlogi, ktore dzialaja BEZ karty dowodowej. |
| `_otwarcie_formulka(zdanie)` *(wewn.)* | Czy zdanie zaczyna sie od zapowiedzi ruchu zamiast od samego ruchu. |
| `sprawdz_fakty(conn, run_id, post)` | Szuka faktów do komentarza, zamiast pozwolić modelowi pisać z pamięci. |
| `bez_malpy_w_nazwie_paczki(tekst)` | Zdejmuje `@` z nazwy paczki o ksztalcie `@zakres/nazwa`. |
| `bez_wstrzykniecia(tekst, wlasny_adres_ok)` | Czy w naszym tekscie nie ma sladu cudzych POLECEN. |
| `_status_twierdzenia(c)` *(wewn.)* | Status twierdzenia, znormalizowany. NIEZNANA ETYKIETA ZNACZY `unverified`. |
| `_rekord_do_weryfikacji(note_type, evidence)` *(wewn.)* | Kontekst dla weryfikatora: rekord, z ktorego notka powstala. |
| `karta_do_weryfikacji(tytul, card)` | To samo, co `_rekord_do_weryfikacji`, ale dla karty artykulu. |
| `_liczby(tekst)` *(wewn.)* | — |
| `zdania_o_warsztacie(body)` | Zdania artykulu, ktore mowia o naszym researchu zamiast o temacie. |
| `popraw_bez_pokrycia(conn, run_id, body, card, bez_pokrycia)` | (poprawiony tekst, log). Nigdy nie podnosi wyjatku — awaria = tekst jak byl. |
| `_json_weryfikacji(raw)` *(wewn.)* | Obiekt weryfikacji z odpowiedzi albo None, gdy JSON-u w niej nie ma. |
| `_weryfikacja_bez_jsonu(conn, run_id, raw, prompt, szukaj)` *(wewn.)* | Druga szansa dla weryfikacji, ktora oddala proze. Nigdy nie oddaje `safe_to_post` |
| `skrot_weryfikacji(kandydat)` | Co sprawdzenie faktow zrobilo z tekstem notki — krotko, do dziennika (statystyki `co_dziala.py`). |
| `zweryfikuj(conn, run_id, tekst, kontekst, szukaj)` | Sprawdza to, co model NAPISAŁ — nie to, czego szukał przed pisaniem. |
| `_zapora_notki(tekst)` *(wewn.)* | Pusty napis, gdy tekst notki przechodzi zapory. Inaczej powod. |
| `_zapora_komentarza(tekst)` *(wewn.)* | To samo dla komentarza — ale komentarz ma zapore o jedna wiecej. |
| `_liczby_zarzutu(c)` *(wewn.)* | Liczby z zarzutu, znormalizowane — po nich rozpoznajemy TEN SAM fakt. |
| `_slowa_zarzutu(c)` *(wewn.)* | Slowa trescioweko z samego twierdzenia — drugi sygnal tozsamosci. |
| `_adres_zarzutu(c)` *(wewn.)* | — |
| `_ten_sam_zarzut(a, b)` *(wewn.)* | Czy dwa zarzuty mowia o tym samym fakcie. ZACHOWAWCZO, i to celowo. |
| `napraw_mysl(conn, run_id, tekst, audyt)` | Naprawa notki MYSL (16.11.2026): obalone twierdzenie wychodzi z tekstu, bo nie ma materialu do poprawy. |
| `napraw_obalone(conn, run_id, tekst, audyt)` | Poprawia zdanie, ktoremu zapis przeczy. Nie wycina go i nie blokuje tekstu. |
| `_wczytaj_z_zapasem(sciezka, parser)` *(wewn.)* | Plik czytany raz na zmiane (rozmiar i czas modyfikacji), nie przy kazdym celu. |
| `_linie_jsonl(sciezka, filtr)` *(wewn.)* | Wiersze pliku JSONL; `filtr` = napisy, z ktorych choc jeden musi byc w linii |
| `_rozmowy_z_dziennika(sciezka)` *(wewn.)* | — |
| `_reakcje_komentarzy(sciezka)` *(wewn.)* | {nasz numer: (polubienia, odpowiedzi)} — najwyzsze zmierzone. |
| `_ostatni_czytelnicy(sciezka)` *(wewn.)* | Uchwyty z ostatniego zrzutu, w ktorym dana grupa zostala odczytana. |
| `_uchwyt_wpisu(w)` *(wewn.)* | — |
| `pamiec_rozmowcy(uchwyt, teraz)` | Co wlasny dziennik wie o wczesniejszych rozmowach z ta osoba (E21). |
| `los_stale(nazwa, klucz)` | Liczba z [0, 1) stala dla pary (nazwa, klucz) — ten sam cel zawsze dostaje to samo losowanie. |
| `ramie_stale(nazwa, klucz, dzien)` | Jak `ramie`, ale BEZ daty w losowaniu: ten sam klucz zawsze to samo ramie, a okno dat nadal obowiazuje. |
| `zasady_stylu(tekst, min_slow)` | Ktore z zasad stylu z 28.10.2026 komentarz lamie. Bez modelu; LOG, nie bramka. |
| `_bez_podrobionych_blokow(tekst)` *(wewn.)* | — |
| `comment_on(conn, run_id, post, fakty)` | Komentarz do cudzego posta — do szuflady. |
| `fallback_card(question, evidence)` | Karta złożona z dowodów bez modelu — gdy synteza padnie. |
| `_slot_twierdzenia(c)` *(wewn.)* | — |
| `przytnij_ze_slotami(twierdzenia, limit)` | Do `limit` twierdzen, najpierw po jednym z kazdego slotu, potem reszta. |
| `synthesis(conn, run_id, question, evidence, tryb)` | Etap 6 — karta dowodowa (DeepSeek). |
| `_do_porownania(tekst)` *(wewn.)* | Postac do porownania cytatu z dokumentem. Minimalna i celowo taka. |
| `cytat_jest_w_dokumencie(cytat, tekst)` | Czy ten fragment NAPRAWDE stoi w tym dokumencie. |
| `classify(conn, run_id, question, corpus)` | Etap 5 — klasyfikacja i wyciąg fragmentów (DeepSeek). |
| `_host_w(host, lista)` *(wewn.)* | — |
| `_slowa_klucza(klucz)` *(wewn.)* | (slowa nazwy, znaczniki wersji) klucza historii, male litery. |
| `_slowo_w(slowo, tekst_niski)` *(wewn.)* | — |
| `_klucz_w_tekscie(klucz, tekst_niski)` *(wewn.)* | Klucz stoi w tekscie: KAZDY znacznik wersji i co najmniej jedno slowo nazwy. |
| `_historia_w_tekscie(klucze, tekst)` *(wewn.)* | Czy tekst jest o TEJ historii — z wersja, gdy ktorykolwiek klucz ja ma. |
| `_domena_aktora(host, klucze, rekord)` *(wewn.)* | Czy host nalezy do aktora historii: czlon hosta = slowo klucza albo rekordu. |
| `klasa_zrodla(url, tekst, klucze, rekord)` | PRIMARY | INDEPENDENT | SECONDARY | LISTING | VOICE — kodem (spec §6). |
| `_adres_karty(url)` *(wewn.)* | Adres do porownan w karcie: bez schematu, `www.`, koncowego `/` i znacznikow kampanii. |
| `_dowod_w_fragmentach(dowod, fragmenty)` *(wewn.)* | Dowod twierdzenia stoi DOSLOWNIE w ktoryms fragmencie tego samego adresu. |
| `_liczby_twierdzenia(tekst, ze_wszystkimi)` *(wewn.)* | Liczby, ktore twierdzenie PODAJE: bez wersji i bez lat. |
| `_liczba_w_cytacie(liczba, cytat)` *(wewn.)* | — |
| `_iso_daty(x)` *(wewn.)* | — |
| `_daty_w_tekscie(tekst)` *(wewn.)* | Daty zapisane w tekscie (ISO, „October 23, 2026", „23 Oct 2026"). |
| `_rodzaj_twierdzenia(podany, klasa)` *(wewn.)* | Rodzaj twierdzenia: model proponuje, kod nie pozwala go PODNIESC. |
| `sprawdz_karte(card, evidence, klucze, rekord)` | Karta sledztwa sprawdzona KODEM (spec §6 „Source classes", „Verification chain" 2-3). |
| `_dobierz_przegladarka(conn, run_id, brakujace, juz_mamy)` *(wewn.)* | Drugie podejscie do stron, ktore zwyklemu pobieraniu daly pusty szkielet. |
| `fetch(conn, run_id, sources)` | Etap 4 — pobranie stron. Zwykły HTTP, żadnego modelu, 0 USD. |
| `_host(url)` *(wewn.)* | — |
| `hosty_ktore_nigdy_nie_dzialaly(conn, min_prob)` | Hosty, ktore probowalismy >=2 razy i ANI RAZU sie nie udalo. |
| `discovery(conn, run_id, question, recent_domains, tylko_pierwotne)` | Etap 3 — dyskoveria zrodel (DeepSeek V4 Pro + web_search dostawcy). |
| `feasibility(conn, run_id, topics)` | Etap 2 — tani odsiew przed drogą dyskoverią (DeepSeek). |
| `podsumowanie_dzialan(dni)` | Ile czego WYSZLO w ostatnich `dni` dniach, wobec normy z configu. |
| `powody_porazek(dni)` | Dlaczego dzialania sie NIE UDALY — pogrupowane, najczestsze pierwsze. |
| `_powod_przegranej(klucz_zwyciezcy, klucz_tematu)` *(wewn.)* | Ktory skladnik klucza sortowania ROZSTRZYGNAL, i jakimi wartosciami. |
| `_pisze_do_produkcji(sciezka)` *(wewn.)* | Czy ta sciezka to PRAWDZIWY katalog danych, a nie katalog testu. |
| `zapisz_przegranych(przegrani, run_id)` | Dopisuje do dziennika tematy, ktore NIE wygraly, z powodem przegranej. |
| `pick_topic(topics, assessments, run_id, wczesniejsze)` | Wybiera temat leksykograficznie wedlug dziewieciu kryteriow. |
| `scout(conn, run_id, count)` | Etap 1 — skaut tematow (DeepSeek V4 Pro). |
| `bank_fragmentow(conn, dni)` | Nieuzyte fragmenty ze wszystkich artykulow — zaplacone i nieprzeczytane. |
| `bibliotekarz(conn, run_id, bank)` | Grupuje bank po MECHANIZMIE. Model proponuje, KOD weryfikuje. |
| `wczytaj_bank_notek()` | Gotowe notki czekajace na swoj moment. Plik, nie tabela — limit czterech |
| `dopisz_do_banku_notek(notki)` | Dokłada notki do banku, pomijajac te, ktore juz tam sa. |
| `wez_z_banku_notek(ile)` | Wyjmuje najstarsze niewykorzystane notki i ZNACZY je jako wyjete. |
| `stan_banku_notek()` | Ile mamy zapasu — do wypisania przy starcie przebiegu. |
| `warto_pisac(conn, run_id, card)` | Assess a supported explanation, a corrected belief or an open outcome. |
| `zbierz_pytania(wpisy)` | Wyławia z odpowiedzi czytelnikow te, ktore sa PYTANIAMI, i zapisuje je. |
| `wczytaj_pytania()` | Pula pytan czytelnikow. Uszkodzony plik to pusta pula, nie awaria. |
| `pytania_dla_skauta(ile)` | Najswiezsze pytania czytelnikow, gotowe do wklejenia w prompt skauta. |
| `_to_pdf(odpowiedz, url)` *(wewn.)* | Czy to PDF. Naglowek jest wiarygodniejszy od koncowki adresu. |
| `_tekst_z_pdf(dane, max_stron)` *(wewn.)* | Warstwa tekstowa PDF-a. |
| `bramka_kandydata(k)` | Require substance and a source; myth-breaking and second person are optional. |
| `wczytaj_indeks()` | Indeks kandydatow. Uszkodzony plik NIE udaje juz pustego banku. |
| `_zapisz_indeks(indeks)` *(wewn.)* | Zapis ATOMOWY: najpierw plik obok, potem podmiana jednym ruchem. |
| `_stale_sygnaly(topics, pola)` *(wewn.)* | Ktore z pol mialy TE SAMA wartosc u WSZYSTKICH kandydatow. |
| `_precedens_ok(p)` *(wewn.)* | Czy ten wpis to naprawde precedens, a nie wypelniacz. |
| `_wspolna_kotwica(a, b)` *(wewn.)* | Czy oba zdania mowia o tej samej NAZWIE albo tej samej LICZBIE. |
| `_dzieli_temat(a, b)` *(wewn.)* | Czy oba zdania mowia o tym samym bohaterze — SZEROKO, na potrzeby pytania. |
| `_powtorka_wg_modelu(nowy, z_banku, conn, run_id)` *(wewn.)* | Czy `nowy` powtarza ktoras z pozycji `z_banku`. (numer albo 0, powod). |
| `opublikowane_teksty(limit)` | Tresci, ktore NAPRAWDE wyszly na konto — notki i artykuly z dziennika. |
| `dopisz_kandydatow(kandydaci, conn, run_id)` | Przepuszcza kandydatow przez bramke i dokłada do indeksu. |
| `wez_kandydatow(ile)` | Wyjmuje kandydatow gotowych do pisania i ZNACZY ich jako uzytych. |
| `co_zadzialalo()` | ODBIOR NASZYCH NOTEK PO STYKACH — material dla sedziego banku. |
| `sparuj_bank(conn, run_id)` | Scala fakty, ktore sa TA SAMA historia. Jedyne pytanie o ZBIOR, nie o pozycje. |
| `posortuj_bank(conn, run_id, ile)` | Ustawia bank pomyslow od najmocniejszego i wyrzuca slabe. |
| `_termin_waznosci(dni)` *(wewn.)* | Kiedy ta kandydatura przestaje byc tematem. Data z godzina, w UTC. |
| `_po_terminie(k)` *(wewn.)* | Czy kandydatura jest juz po swoim terminie przydatnosci. |
| `bank_pelny()` | Czy zapas wystarczy, zeby NIE placic za nowe szukanie. |
| `oznacz_uzyty(fakt, id_notki)` | Znaczy w indeksie fakt, ktory NAPRAWDE wyszedl w swiat. |
| `zwroc_kandydatow(kandydaci)` | Oddaje do puli kandydatow, ktorych ostatecznie NIE uzyto. |
| `stan_indeksu()` | Ile mamy zapasu i ile odsialismy — do wypisania przy starcie. |
| `korpus_fedreg(ile_dokumentow, ile_gestych)` | Preambuly przepisow, w ktorych regulator ODPOWIADA na zastrzezenia. |
| `kandydaci_z_fedreg(conn, run_id, dokument)` | Wyciaga kandydatow z jednej preambuly i oddaje w ksztalcie indeksu. |

### `browser.py` — cała styczność z Substackiem; nie woła modelu

6481 wierszy, 129 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `wlasciwe_konto(page)` | Czy jestesmy na WLASCIWYM koncie tuz przed publikacja. |
| `pod_rzad_nieudanych(rodzaj)` | Ile porazek tego rodzaju poszlo BEZPOSREDNIO po sobie w tym przebiegu. |
| `slad_przebiegu()` | Podsumowanie tego, co ten proces zrobil — do wypisania na koncu. |
| `dopisz_wynik(rodzaj, wynik, **szczegoly)` | Jeden wpis na dzialanie — takze wtedy, gdy sie NIE UDALO, i z powodem. |
| `zapisz_w_dzienniku(rodzaj, **szczegoly)` | Dziennik DZIALAN, nie wywolan modelu. |
| `z_dziennika_dzis()` | Ile komentarzy i polubien poszlo dzis — wedlug naszego zapisu. |
| `_persona_odrzuca(tekst, rodzaj)` *(wewn.)* | FILTR WYJSCIA PERSONY (`persona.wyjscie_ok`), jedno miejsce dla wszystkich publikacji tekstu: gdy flaga `config.PERSONA` jest wlaczona |
| `naprawde_wyslac(wyslij, co)` | Ostatnie sito przed KAZDYM dzialaniem widocznym publicznie. |
| `zalogowany(context)` | Twarde sprawdzenie: albo jest ciasteczko sesji, albo go nie ma. |
| `dni_do_wygasniecia()` | Ile dni zostało sesji. None, gdy sesji nie ma wcale. |
| `wymagaj_sesji()` | Sprawdza sesję przed pracą i mówi wprost, gdy trzeba się zalogować. |
| `_chrome_odpowiada()` *(wewn.)* | — |
| `uruchom_chrome()` | Otwiera Chrome na trwałym profilu agenta, jeśli jeszcze nie działa. |
| `rozgrzej(context)` | Pozwala Cloudflare wydać zgodę dla adresu, z którego akurat działamy. |
| `plaski(tekst)` | Tekst sprowadzony do znakow, ktore SAMI piszemy — do POROWNYWANIA. |
| `api_json(page, sciezka, baza)` | Czyta API WCHODZĄC na adres, zamiast wołać `fetch` ze strony. |
| `podlacz_sie()` | Podłącza się do Chrome'a, którego uruchomił i zalogował WŁAŚCICIEL. |
| `sprawdz_sesje()` | Czy Chrome właściciela jest zalogowany i co agent w nim widzi. |
| `odswiez_plik_sesji()` | Zapisuje stan ZYWEJ sesji (Chrome serwera) do pliku i oddaje, ile dni jej zostalo. |
| `sprawdz_serwer()` | Odpowiada na JEDNO pytanie: czy zapisana sesja żyje z adresu tego serwera. |
| `zaloguj()` | Otwiera prawdziwe okno przeglądarki i czeka, aż właściciel się zaloguje. |
| `rozpoznanie()` | Sprawdza, czy agent umie się poruszać po zalogowanym koncie. |
| `_plaskie(galaz)` *(wewn.)* | Rozwija gałąź wątku do płaskiej listy komentarzy. |
| `_kiedy(c)` *(wewn.)* | — |
| `ile_dzis_wystawione()` | Ile notek, komentarzy i polubien poszlo dzisiaj. |
| `statystyki_pozycji(pozycje)` | Pobiera statystyki NASZYCH tresci — jedna przegladarka na cala liste. |
| `_ludzie_z_zakladki_ze_stanem(page)` *(wewn.)* | Kto jest na tej zakladce ORAZ czy zakladke w ogole udalo sie odczytac. |
| `_ludzie_z_zakladki(page)` *(wewn.)* | Sama lista ludzi z zakladki. Dla wolajacych, ktorych stan nie obchodzi. |
| `_ludzie_gdy_wstana(page, sekund)` *(wewn.)* | Jak `_ludzie_z_zakladki_ze_stanem`, ale pusta lista dostaje czas. |
| `_opis_pustej_zakladki(page)` *(wewn.)* | Co stoi na pustej zakladce — same liczby, bez nazw osob. |
| `kto_nas_czyta(page)` | KTO nas obserwuje i subskrybuje — imiennie i z data. |
| `_puste_wbrew_licznikowi(kto, licznik)` *(wewn.)* | Grupy ODCZYTANE, ale puste, choc licznik profilu z tej chwili mowi inaczej. |
| `zapisz_czytelnikow(page, licznik)` | Zrzut listy czytelnikow do pliku, jeden wiersz na wywolanie. |
| `kogo_obserwujemy()` | Kogo juz obserwujemy — Z DYSKU, BEZ SIECI. |
| `_zapisz_kogo_obserwujemy(pamiec)` *(wewn.)* | Nigdy nie przerywa dzialania — to pamiec pomocnicza, nie warunek pracy. |
| `zapamietaj_obserwowanego(uchwyt, host)` | Dopisuje JEDNEGO do pamieci — po udanej obserwacji albo po zastaniu |
| `czy_juz_obserwujemy(host, pamiec)` | Czy ten HOST wskazuje kogos, kogo juz obserwujemy. Bez sieci. |
| `odswiez_kogo_obserwujemy(page)` | Dopisuje do pamieci ze strony `/@my/following` i z dziennika. Wymaga OTWARTEJ sesji. |
| `_obserwowani_z_dziennika()` *(wewn.)* | Uchwyty, o ktorych DZIENNIK wie, ze je obserwujemy: {uchwyt: kiedy}. |
| `zapisz_wzrost_konta(profil)` | Ilu nas czyta DZISIAJ — jedna linia na pomiar, historia zostaje. |
| `_wiersze_zrodel(dane)` *(wewn.)* | Lista pozycji z odpowiedzi o zrodlach — niezaleznie od klucza. |
| `_cos_w_odpowiedzi(dane)` *(wewn.)* | Czy odpowiedz W OGOLE cos niesie — odroznia „pusto" od „nie wiem". |
| `_suma_pola(wiersze, *pola)` *(wewn.)* | Suma pierwszego istniejacego pola po wierszach. |
| `_z_miar(wezel, nazwy)` *(wewn.)* | Liczba z `metrics: [{"name": "Subscribers", "total": 5}, ...]`. |
| `_zapisy_wezla(wezel)` *(wewn.)* | Zapisy z jednej galezi — obojetne, w ktorym z dwoch ksztaltow przyszly. |
| `_z_totali(dane, nazwy)` *(wewn.)* | Liczba z pola `totals` — panel podaje je LISTA, nie slownikiem. |
| `_zapisy_ogolem(dane)` *(wewn.)* | Laczna liczba zapisow z drzewa `growth/sources`, albo `None`. |
| `_zapisy_per_notka(dane)` *(wewn.)* | {numer notki: zapisy} — z dowolnie zagniezdzonego drzewa. |
| `zapisz_zrodla_ruchu(page, dni)` | SKAD naprawde biora sie zapisy — tabela zrodel, jedna linia na odczyt. |
| `_artykuly_z_panelu(page, baza)` *(wewn.)* | Nasze artykuly razem ze statystykami — JEDNYM zapytaniem. |
| `nasze_pozycje_do_pomiaru(page, ile)` | Co wystawilismy i ma wlasny numer — czyli co da sie zmierzyc. |
| `dopisz_skutki()` | Dopisuje do dziennika, CO Z NASZYCH DZIALAN WYNIKLO. |
| `_przodkowie(komentarz)` *(wewn.)* | Numery przodkow z `ancestor_path`, od korzenia w dol. |
| `korzen_rozmowy(komentarz)` | Numer komentarza, ktory zaczal galaz, w ktorej stoi `komentarz`. |
| `nasze_odpowiedzi_w_rozmowie(komentarze, korzen, moje_id)` | Ile razy JUZ odpisalismy pod `korzen`. |
| `limit_rozmowy(rozmowca_id)` | Ile razy wolno nam odpisac w jednej rozmowie z ta osoba. |
| `_komentarze_galezi(page, komentarz, korzen, post, pamiec)` *(wewn.)* | Wszystkie komentarze galezi `korzen` — jedno zapytanie na galaz. |
| `_nasz_komentarz_w_cudzym_watku(nasz, moje_id, wpisy)` *(wewn.)* | Czy `nasz` to NASZ komentarz stojacy w watku, ktory zaczal ktos inny. |
| `_wlasciciel_korzenia(page, korzen, wpisy, pamiec)` *(wewn.)* | `user_id` autora korzenia watku (notki) albo None, gdy nie umiemy ustalic. |
| `odpowiedzi_na_nasze_komentarze(ile)` | Odpowiedzi na NASZE komentarze zostawione pod CUDZYMI tekstami. |
| `komentarze_pod_artykulami(ile)` | Cudze komentarze pod NASZYMI artykulami, na ktore nie odpisalismy. |
| `nieodpowiedziane(ile)` | Cudze odpowiedzi pod naszymi notkami, na które jeszcze nie odpisaliśmy. |
| `sluchaj_publikacji(page)` | Zbiera kody odpowiedzi na zapytania PUBLIKUJACE. |
| `id_z_odpowiedzi(odpowiedzi)` | Identyfikator notki, ktory Substack oddal przy zapisie. |
| `numer_naszej_notki(page, tekst, prob)` | Numer notki odczytany z NASZEGO PROFILU po jej tresci. |
| `potwierdz_notke(page, tekst, prob)` | Pyta Substacka, czy notka naprawdę wisi na naszym profilu. |
| `_autor_przy_przycisku(przycisk)` *(wewn.)* | Kto napisal wpis, przy ktorym stoi ten przycisk. |
| `_uchwyt_wezla(lokator)` *(wewn.)* | Uchwyt do KONKRETNEGO wezla DOM, albo None. Nie podnosi wyjatku. |
| `_stan_przycisku(uchwyt)` *(wewn.)* | Jak przycisk wyglada — wszystkie sygnaly naraz, sklejone w jeden napis. |
| `potwierdz_polubienie(uchwyt, przed)` | Czy przycisk po klknieciu wyglada inaczej niz przed nim. |
| `polub_w_kanale(ile, wyslij)` | Polubienia w kanale czytelnika. |
| `bez_publikacji(profil)` | Czy publiczny profil MOWI, ze konto nie ma publikacji. Brak pol to „nie wiem". |
| `konto_male(profil, maksimum)` | Czy publiczny profil mieści się w sufcie odbiorcow. NIEZNANY ROZMIAR TO NIE DOWOD. |
| `konto_za_duze(handle, sufit, co)` | Czy sito kaze pominac konto — `powod_pominiecia` jako tak/nie. |
| `powod_pominiecia(handle, sufit, co)` | Dlaczego pominac konto ("" = wpusc) — SPRAWDZANE ZANIM ZAPLACIMY CZAS. |
| `_klik_na_profilu(handle, napisy, rodzaj, wyslij)` *(wewn.)* | Klika JEDEN konkretny przycisk na cudzym profilu — i tylko jego. |
| `pobierz_subskrybentow()` | Czyta liste subskrybentow z WLASNEGO panelu, wlasna sesja. |
| `zloz_wiersze_subskrybentow(surowe)` | Sklada wiersze z komorek tabeli panelu: adres, typ i data rozpoczecia. |
| `_wiersze_subskrybentow(page)` *(wewn.)* | Czyta komorki tabeli z panelu i oddaje je zlozone. |
| `_pozycje_menu(page)` *(wewn.)* | Teksty pozycji OTWARTEGO menu, w kolejnosci ekranu. Nic nie klika. |
| `_otworz_menu_profilu(page)` *(wewn.)* | Klika kolko „..." w naglowku profilu. Otwarcie menu nie zmienia stanu. |
| `potwierdz_obserwacje(page)` | Czy menu profilu mowi teraz, ze go OBSERWUJEMY. Otwiera menu i czyta. |
| `obserwuj_profil(handle, wyslij)` | Obserwuje cudzy profil — jego notki trafiaja do naszego kanalu. |
| `kogo_polecamy(page)` | Kogo nasza publikacja poleca — z API panelu, nie z pamieci. |
| `_numer_polecanej(w)` *(wewn.)* | Numer polecanej publikacji z wiersza `kogo_polecamy` (nowy i stary ksztalt). |
| `stan_rekomendacji(page)` | Rekomendacje w obie strony — do `rekomendacje.jsonl` (E20). |
| `zapisz_rekomendacje(page)` | Dopisuje `stan_rekomendacji` do pliku; porazka nie przerywa pomiaru. |
| `polec_publikacje(fraza, powod, wyslij)` | Dodaje REKOMENDACJE publikacji. Domyslnie wypelnia i NIE zatwierdza. |
| `zasubskrybuj(handle, wyslij)` | Subskrybuje cudzy profil. Ląduje w skrzynce właściciela, więc wąsko. |
| `_esc(t)` *(wewn.)* | — |
| `rozbierz_artykul(sciezka)` | Rozkłada plik artykułu na tytuł, podtytuł i treść jako HTML. |
| `wypelnij_artykul(page, artykul, obraz)` | Wkłada tytuł, podtytuł, grafikę i treść do otwartego edytora. |
| `wstaw_przycisk_subskrypcji(page)` | Jeden przycisk subskrypcji, po ostatnim akapicie a przed źródłami. |
| `tresc_oswiadczenia()` | Oświadczenie „Jak to robię" — z pliku, nie z drugiej kopii w kodzie. |
| `ustaw_oswiadczenie_ai(wyslij)` | Ustawia stałe oświadczenie pokazywane każdemu, kto skanuje nas pod kątem AI. |
| `nieudane_odpowiedzi_pod_artykulem(komentarz_id, gdzie, komu)` | Ile razy obecna metoda NIE odpisala na ten komentarz pod artykulem. Bez sieci. |
| `nieudane_odpowiedzi_w_watku(pod_id)` | Ile razy NIE udalo sie odpisac na ten komentarz w watku pod notka. Bez sieci. |
| `_alnum(tekst)` *(wewn.)* | Tylko litery i cyfry, male: porownanie odporne na to, co edytor robi z cudzyslowami, spacjami i znakami nowej linii. |
| `wpisz_do_pola(page, pole, tekst)` | Wpisz `tekst` w edytor tak, zeby w polu stal WYLACZNIE on; inaczej RuntimeError i NIC nie jest wysylane. |
| `wystaw_odpowiedz_pod_artykulem(url_artykulu, autor, tekst, wyslij, kontekst)` | Odpowiada pod KONKRETNYM komentarzem pod naszym artykułem. |
| `potwierdz_artykul(page, tytul)` | Pyta Substacka, czy artykuł naprawdę jest opublikowany. |
| `_przyciski_okna(page)` *(wewn.)* | (napis, element) widocznych przyciskow okna ustawien. |
| `wylacz_wykrywanie_ai_artykulu(page)` | Klika w oknie ustawien artykulu przelacznik wykrywania AI (ustawienie platformy, sterowane przez autora). |
| `wystaw_artykul(sciezka_md, sciezka_png, wyslij)` | Wystawia artykuł na Substacku. Domyślnie WYPEŁNIA i NIE WYSYŁA. |
| `_watek_z_paginacja(page, nid, stron)` *(wewn.)* | Caly watek notki — ze WSZYSTKICH stron, nie tylko z pierwszej. |
| `potwierdz_odpowiedz(page, note_id, tekst)` | Pyta Substacka, czy nasza odpowiedź naprawdę jest w wątku — i KTORA. |
| `wystaw_odpowiedz(note_id, tekst, wyslij, kontekst, rodzaj)` | Odpowiada w watku — pod nasza notka albo w cudzej dyskusji. |
| `zdejmij_plakietke_ai(page, id_notki)` | Wylacza wykrywanie AI przy jednej notce. Sciezka z interfejsu Substacka. |
| `wystaw_notke(tekst, wyslij, typ, forma, model, fakt_ranga, fakt_klucz, styk, zrodlo_data, pomiar)` | Wystawia notkę. Domyślnie WYPEŁNIA i NIE WYSYŁA. |
| `zapamietaj_platny_host(host, prawo)` | Host, ktory wprost mowi, ze komentowac moga tylko placacy. |
| `hosty_tylko_dla_placacych()` | Hosty, gdzie komentowac moga tylko placacy — do odsiania PRZED ocena. |
| `zapomnij_platny_host(host)` | Udany komentarz kasuje host z listy — wydawca mogl zmienic ustawienia. |
| `adresy_gdzie_juz_komentowalismy()` | Adresy wpisow, pod ktorymi nasz komentarz JUZ stoi — do odsiania PRZED ocena. |
| `hosty_gdzie_komentarz_nie_wchodzi(min_prob, dni)` | Hosty, gdzie w ostatnich `dni` dniach probowalismy >=2 razy i ANI RAZ |
| `_otworz_pole_komentarza(page, url)` *(wewn.)* | Ten sam edytor przy sprawdzeniu przed pisaniem i przy publikacji. |
| `mozna_komentowac(url)` | Czy pod tym tekstem wolno nam w ogóle napisać. |
| `uchwyt_publikacji(host)` | Nazwa konta do obserwowania — z hosta albo, gdy trzeba, z API. |
| `juz_sie_odezwalismy(page, url)` | Czy JUZ napisalismy cokolwiek pod tym postem albo pod ta notka. |
| `bez_znacznikow(html)` | Sam tekst, bez HTML-a. Do promptu notki promujacej szlo 9000 znakow |
| `potwierdz_adres_artykulu(page, tytul)` | Prawdziwy adres opublikowanego artykulu — od Substacka, nie z tytulu. |
| `potwierdz_komentarz(page, url, tekst)` | Pyta Substacka, czy komentarz naprawdę wisi — zamiast wierzyć kliknięciu. |
| `wystaw_komentarz(url, tekst, wyslij, kontekst)` | Wystawia komentarz pod cudzym postem. Domyślnie WYPEŁNIA i NIE WYSYŁA. |
| `read_pages(urls)` | Otwiera strony w przeglądarce i zwraca ich widoczny tekst. |
| `_odcisk_notki(tekst)` *(wewn.)* | Odcisk cudzej notki BEZ etykiety wieku, ktora zmienia sie co minute (4.10.2026). |
| `_odciski_restackow_z_dziennika(dni)` *(wewn.)* | Odciski notek, ktore podalismy dalej w ostatnich `dni` dniach (pole `zrodlo`). Bez sieci. |
| `restackuj_w_kanale(ile, decyzja, wyslij, limit_autorow)` | Podaje dalej cudze notki z wlasnym zdaniem. |
| `_notka_przy_przycisku(przycisk)` *(wewn.)* | Tresc i autor notki, przy ktorej stoi ten przycisk. |
| `uchwyty_z_odsylaczy(hrefy)` | `/@nazwa` z odsylaczy kontenera notki, malymi literami, bez powtorzen (16.11.2026). |
| `notka_konta_siostrzanego(notka)` | Czy w kontenerze notki jest profil konta siostrzanego (`config.UCHWYTY_SIOSTRZANE`). |

### `llm.py` — JEDYNA warstwa dostępu do modeli i liczenia kosztu

1243 wierszy, 23 funkcji na poziomie modułu, 5 klas

| funkcja | co robi |
|---|---|
| `_zapamietaj_model(model)` *(wewn.)* | Transport: zapisz nazwe modelu z odpowiedzi dostawcy (albo nic). |
| `_model_z_odpowiedzi()` *(wewn.)* | — |
| `_z_terminem(fn, termin_s)` *(wewn.)* | `fn()` z terminem CALKOWITYM, liczonym zegarem — albo `httpx.ReadTimeout`. |
| `_zawieszenie(exc, trwalo_s)` *(wewn.)* | Czy nieudana proba to zawieszenie dostawcy, a nie zwykly blad odpowiedzi. |
| `dostawca(model)` | Kto wystawia rachunek za ten model. |
| `_preflight(purpose, conn, run_id, model)` *(wewn.)* | Warunki, które decydują, czy wywołanie może się w ogóle udać. |
| `_narzedzie_wyszukiwania(model)` *(wewn.)* | Nazwa narzedzia wyszukiwania; ostrzega RAZ NA PROCES o braku wpisu. |
| `_cost(model, tokens_in, tokens_out, web_searches, cache_hit)` *(wewn.)* | — |
| `_log(purpose, model, tin, tout, searches, usd, verified)` *(wewn.)* | — |
| `effort_dziala(model)` | Czy model przyjmuje `output_config.effort` — po DOSTAWCY i rodzinie, nie po nazwie. |
| `_call_claude(purpose, system, user, web_search, model, max_szukan)` *(wewn.)* | — |
| `_call_deepseek_responses(purpose, system, user, model)` *(wewn.)* | DeepSeek przez /responses z server-side `web_search`. |
| `_deepseek_pick_from_urls(purpose, system, user, urls, model)` *(wewn.)* | Drugie, tanie wywołanie: wybierz z adresów, które wyszukiwanie już zwróciło. |
| `_call_deepseek_z_siecia(purpose, system, user, model, max_szukan)` *(wewn.)* | DeepSeek z wyszukiwaniem przez endpoint zgodny z API Anthropic. |
| `_call_deepseek(purpose, system, user)` *(wewn.)* | — |
| `_call_mimo(purpose, system, user)` *(wewn.)* | Xiaomi MiMo przez API zgodne z OpenAI (`/v1/chat/completions`), BEZ szukania. |
| `przejsciowy(exc)` | Czy ten błąd ma szansę minąć sam. |
| `call(purpose, system, user)` | Woła model właściwy dla etapu i zapisuje koszt. Zwraca tekst odpowiedzi. |
| `koszt_obrazu(model, usage)` | Image API usage at published rates; unknown versions remain estimates. |
| `obraz(opis)` | Generuje grafikę do artykułu i zapisuje jej koszt tam, gdzie resztę. |
| `_obiekty_json(tekst)` *(wewn.)* | Kolejne ZBILANSOWANE obiekty JSON w tekscie, od lewej. |
| `ratuj_json(purpose, tekst, ksztalt)` | Drugie podejście do odpowiedzi, która nie zawierała JSON-a. |
| `parse_json(text)` | Wyciąga obiekt JSON z odpowiedzi modelu. |

### `gates.py` — bramki jakości; żadna nie blokuje

581 wierszy, 18 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_digit_tokens(text)` *(wewn.)* | — |
| `_niepobrane(card)` *(wewn.)* | Twierdzenia oznaczone `not_fetched` — dolozone, nie wyciagniete. |
| `_korpus_pobranych(card)` *(wewn.)* | Liczby z materialu, ktory NAPRAWDE pobralismy. |
| `numbers_outside_corpus(body, card)` | Liczby w tekście, których nie ma nigdzie w POBRANYM materiale. |
| `deterministic_floors(body, card, poprzednie)` | Podłogi bez modelu: 0 USD, milisekundy, zero wywołań. |
| `_akapity(body)` *(wewn.)* | — |
| `zastrzezenia(body)` | Zastrzezenia w pierwszej osobie. Budzet: jedno na tekst. |
| `zakazane_otwarcie(body)` | Pierwsze zdanie, jesli kaze czytelnikowi isc cos obejrzec. |
| `statystyki_bez_zrodla(body)` | Zdania, ktore niosa liczbe i udaja, ze maja na nia zrodlo. |
| `niewiadome_na_koncu(body)` | Zbiorczy akapit o niewiadomych w ostatniej trzeciej tekstu. |
| `odcisk_formy(body)` | Zgrubny szkielet tekstu — do porownania z poprzednimi, nie do oceny. |
| `powtorzona_forma(body, poprzednie, prog)` | Czy ten tekst ma ksztalt ktoregos z poprzednich. |
| `uwagi_z_formy(obserwacja, body)` | Zamienia obserwacje modelu w uwagi. MODEL OBSERWUJE, KOD ROZSTRZYGA. |
| `pozycja_w_tekscie(cytat, body)` | Gdzie w tekście stoi ten cytat, jako ułamek długości. Informacja, nie ocena. |
| `szerokosc_podstawy(card)` | Na ilu ODREBNYCH serwisach stoja potwierdzone twierdzenia. |
| `frazy_z_instrukcji(body, dlugosc)` | Czy pisarz wklein do tekstu wlasne polecenie. |
| `verdict(findings)` | Artykuł powstaje ZAWSZE. Decyzja właściciela z 2026-08-15. |
| `zapowiedziany_akapit_granic(body)` | Czy akapit o granicach zaczyna sie od zdania o samym sobie. |

### `db.py` — schemat i zapis

403 wierszy, 11 funkcji na poziomie modułu, 1 klas

| funkcja | co robi |
|---|---|
| `kanal(nazwa)` | Na czas bloku kazde zapisane wywolanie dostaje `akcja = nazwa`. |
| `now()` | — |
| `_odmow_produkcji(db_path)` *(wewn.)* | GLOSNA odmowa: wyjatek, nie ciche pominiecie. |
| `connect(path)` | Otwiera bazę i zakłada schemat, jeśli go nie ma. |
| `_dopisz_brakujace_kolumny(conn)` *(wewn.)* | — |
| `start_run(conn, stage, tryb)` | Nowy przebieg. `tryb` to „produkcja" albo „test". |
| `tryb_przebiegu(conn, run_id)` | Tor, do ktorego nalezy przebieg. |
| `finish_run(conn, run_id, status, stage, note)` | Zamyka wiersz przebiegu. `stage=None` znaczy „NIE RUSZAJ nazwy etapu". |
| `record_call(conn, **fields)` | Zapisuje wywołanie, wstawiając TYLKO te kolumny, które ktoś podał. |
| `spent_usd(conn, since_prefix, tryb)` | Suma kosztów od znacznika czasu zaczynającego się danym prefiksem. |
| `recent_domains(conn, limit)` | Domeny z ostatnich N artykułów — wejście do reguły różnorodności. |

### `kanal.py` — pamięć o cudzych publikacjach

594 wierszy, 22 funkcji na poziomie modułu, 1 klas

| funkcja | co robi |
|---|---|
| `_historia()` *(wewn.)* | — |
| `zapamietaj_komentarz(post)` | Odnotowuje, u kogo dzis komentowalismy. |
| `klucz_publikacji(post)` | Kim jest autor posta. Z ADRESU, bo nazwa publikacji bywa pusta w kanale. |
| `_wiek_minut(data)` *(wewn.)* | — |
| `_za_swiezy(post, widelki)` *(wewn.)* | Czy post jest na tyle swiezy, ze komentarz wygladalby jak czujka bota. |
| `wartosc_celu(x)` | Klucz sortowania celow: WCZESNIE przed GLOSNO. |
| `_za_niedawno_u_nich(post)` *(wewn.)* | Czy komentowalismy u tej publikacji w ostatnich dniach. |
| `_komentarze_celu(x)` *(wewn.)* | Liczba komentarzy pod celem — notki z kanalu nazywaja ja `odpowiedzi`. |
| `za_stary_cel(x, notka)` | Cel starszy niz `config.MAKS_WIEK_*_DO_KOMENTARZA` — tam nikt juz nie czyta. |
| `zywy_watek(x)` | Watek, w ktorym ktos juz jest: `ZYWY_WATEK_KOMENTARZY` albo `ZYWY_WATEK_REAKCJI`. |
| `cichy_watek(x)` | Zero reakcji i zero komentarzy — komentarz pod tym przeczyta tylko autor. |
| `slaby_watek(x)` | Notka starsza niz `SWIEZY_CEL_MIN` z mniej niz `MIN_REAKCJI_CELU_NOTKI` reakcjami. |
| `zywe_najpierw(cele)` | Zywe watki przed cichymi, w obrebie grup kolejnosc bez zmian. |
| `wedlug_odpowiadalnosci(cele, notki)` | Cele od autorow, ktorzy nie odpisuja komentujacym, na koniec kolejki (E23, `odpowiadalnosc.py`). |
| `_klucz_autora(wartosc)` *(wewn.)* | — |
| `trafny_tematycznie(post)` | Znak tematu (AI) w TYTULE albo co najmniej DWA razy w calosci. |
| `_cel_wychodzacy(post)` *(wewn.)* | `@uchwyt` autora notki albo host publikacji; None, gdy nie da sie ustalic. |
| `nowi_kandydaci(czysty, ile_szukanie, ile_notek)` | Swiezi, trafni tematycznie autorzy z wyszukiwarki i kanalu: `@uchwyt` albo host. |
| `odsiej_cele(cele, limit, notki)` | Sito przed ocena celow: za stare, (pod notkami) ciche i slabe, ponad limit autora. |
| `posty_z_kanalu(ile)` | Ostatnie posty z kanalu czytelnika, z liczba komentarzy i reakcji. |
| `notki_z_kanalu(ile)` | Cudze notki, pod ktorymi mozna wejsc w dyskusje. |
| `szukaj_nowych(ile)` | Szuka NOWYCH kont wyszukiwarka Substacka, poza naszym kregiem. |

### `alarm.py` — kontrola sesji, zdrowia i alarm do właściciela

1272 wierszy, 26 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_ustawienia()` *(wewn.)* | — |
| `skonfigurowany()` | — |
| `_ostatnio(klucz)` *(wewn.)* | — |
| `_zapisz(klucz)` *(wewn.)* | — |
| `wyslij(klucz, temat, tresc)` | Wysyła alarm. `klucz` identyfikuje RODZAJ problemu, nie pojedynczy wypadek. |
| `artykul_zalegly()` | Czy gotowy artykul lezy na dysku niewystawiony dluzej niz dobe. |
| `sprawdz_sesje_i_ostrzez()` | Pilnuje jedynej rzeczy, która zatrzymuje agenta bez żadnego błędu. |
| `sprawdz_przebiegi_i_ostrzez(ile)` | Alarmuje, gdy agent pada raz za razem. |
| `max_dzialan_dziennie()` | Ile dzialan na dobe uznajemy jeszcze za normalne — z BIEZACYCH norm. |
| `_polaczenie()` *(wewn.)* | — |
| `cisza()` | Czy agent w ogole cos ostatnio zrobil. |
| `zawieszone()` | Przebiegi, ktore zostaly w stanie RUNNING na zawsze. |
| `dysk()` | — |
| `nadaktywnosc()` | Czy agent nie zapetlil sie i nie zasypuje Substacka. |
| `koszt()` | Czy zblizamy sie do sufitu — dziennego ALBO miesiecznego. |
| `wolumeny()` | Czy agent robi tyle, ile deklaruje — czy tylko wyglada, ze robi. |
| `powtorki()` | Czy agent nie zaczal pisac wciaz tego samego. |
| `kopia_subskrybentow()` | Czy istnieje AKTUALNA kopia listy subskrybentow. |
| `pomiar_wzajemnosci()` | Czy nadal mamy z czego liczyc, kto sie odwzajemnia. |
| `pomiar_statystyk(teraz)` | Czy bot nadal MIERZY swoje tresci — bez tego kazdy eksperyment jest slepy. |
| `pamiec_rozmowcow(teraz)` | E21: czy pamiec rozmowcy naprawde trafia do rozmow, kiedy powinna. |
| `wydarzenie_bez_pokrycia()` | Wydarzenie odhaczone jako obsluzone, a w tresci ani slowa o nim. |
| `bank_bez_tematow()` | Czy w banku zostalo dosc ROZNYCH tematow na dzisiejsze notki. |
| `sprawdz_wszystko()` | Uruchamia komplet kontroli i alarmuje o tym, co znalazl. |
| `przeglad(dni)` | Co agent NAPRAWDE zrobil przez ostatnie dni i gdzie sie pomylil. |
| `_co_z_tego_wyszlo(wpisy)` *(wewn.)* | Czy nasze dzialania w ogole wracaja — i ktore z nich. |

### `style.py` — korpus stylu dla pisarza

127 wierszy, 6 funkcji na poziomie modułu, 1 klas

| funkcja | co robi |
|---|---|
| `_sha256(text)` *(wewn.)* | — |
| `split_paragraphs(raw)` | Deterministyczny podział na akapity; styl końca linii nie zmienia numeracji. |
| `bajty_kanoniczne(raw)` | Bajty korpusu niezależne od tego, jak git zmaterializował plik. |
| `load_examples()` | Zwraca zatwierdzone fragmenty stylu albo rzuca, jeśli korpus się nie zgadza. |
| `load_profiles()` | Profil pozytywny i negatywny stylu artykułu. |
| `corpus_words()` | Wszystkie słowa korpusu — podłoga porównuje tekst z korpusem, nie z alfabetem. |

### `kopia_subskrybentow.py` — kopia jedynego aktywa, którego nie da się odtworzyć

203 wierszy, 4 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_wierszy(tekst)` *(wewn.)* | — |
| `_to_lista_subskrybentow(tekst)` *(wewn.)* | Czy to naprawde eksport listy, a nie przypadkowy plik albo strona HTML. |
| `pobierz_z_panelu()` | Sciaga liste z wlasnego panelu i zapisuje ja jako CSV do `przychodzace/`. |
| `main()` | — |

### `config.py` — wszystkie liczby i decyzje w jednym miejscu (patrz ZAŁĄCZNIK B)

4529 wierszy, 49 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_env(name, default)` *(wewn.)* | — |
| `plik_wyboru_modeli()` | Sciezka stanu zamian. Funkcja, nie stala: `uzyj_katalogu_danych` przestawia |
| `_wybor_modeli_z_pliku(sciezka)` *(wewn.)* | Stan zapisany przez `nowe_modele.py`. Pusty slownik, gdy nie ma albo zepsuty. |
| `zamiany_z_danych(dane)` | Zamiany, ktore wolno zastosowac: znana rola i nazwa o ksztalcie identyfikatora. |
| `_w_tescie_wczesnie()` *(wewn.)* | To samo co `_w_darmowym_tescie` nizej, ale bez wyjatku dla testow platnych. |
| `myslenie_deepseek(etap, siec)` | Kopia ustawienia thinking; None pozostawia domyslne ustawienie API. |
| `_ceny_zamian(stan)` *(wewn.)* | — |
| `stawka_modelu(model)` | Wpis cennika dla modelu; dla nieznanego — cena sprawdzona przy zamianie, |
| `modele_sledztwa_ponizej(stan)` | Opisy rol sledztwa, ktorych model jest starszy niz zalozony albo bez ceny. |
| `model_rozliczeniowy(model, kiedy)` | Model, po ktorego stawce dostawca liczy wywolanie `model` w chwili `kiedy`. |
| `stawka_deepseek(model, kiedy)` | Stawka DeepSeeka z uwzglednieniem pory doby po wejsciu nowej taryfy. |
| `pora_na_publikacje(kiedy)` | Czy teraz wolno wystawiac NOTKI — wg zegara CZYTELNIKOW, nie serwera. |
| `w_szczycie(kiedy)` | Czy teraz obowiazuje droga taryfa. |
| `narzedzie_wyszukiwania(model)` | Nazwa narzedzia wyszukiwania i ewentualne ostrzezenie. |
| `szuka_naprawde(model, kiedy)` | Czy wywolanie `model` z `web_search` naprawde przeszuka siec. |
| `model_do_szukania(etap)` | Kto dostaje wywolanie z siecia, gdy model etapu nie szuka. |
| `max_szukan(etap)` | Limit wyszukiwan jednego wywolania Claude dla etapu. |
| `sufit_dnia(dzien)` | Sufit obowiazujacy W TYM DNIU, nie dzisiaj. |
| `_sufit_dobowy_z_miesiecznego(dzis)` *(wewn.)* | Sufit dobowy LICZONY Z MIESIECZNEGO, a nie wpisany na sztywno. |
| `_env_float(nazwa, domyslnie)` *(wewn.)* | Liczba ze srodowiska, z bezpiecznym powrotem do wartosci domyslnej. |
| `sufit_miesieczny(dzis)` | Sufit miesieczny na DZIS. Po `PODWYZKA_DO` znowu bazowy. |
| `sufit_przebiegu(etap)` | Ktory sufit obowiazuje przebieg o tym etapie. |
| `kotwica_dlugosci(glebokosc)` | Zdanie kalibrujace dlugosc, dobrane do ilosci materialu. |
| `dlugosc_dla(glebokosc)` | Ile slow ma miec artykul o tej glebokosci. |
| `_tokens_for(chars)` *(wewn.)* | — |
| `zakres_slow(forma)` | Ile slow wolno tej formie. JEDNO ZRODLO dla promptu, pomiaru i naprawy. |
| `dzisiaj()` | Dzisiejsza data UTC (ISO) do promptow — NASZA wartosc (kotwica zaufania). |
| `opis_typu_historii(typ)` | Rodzaj historii w prompcie serii lekkiej — NASZA stala (kotwica zaufania), nie tresc zrodel. |
| `dlugosc_serii(ramie)` | Wskazowka dlugosci dla ramienia E22; nieznane albo puste ramie = krotka (on, zasada od 13.11.2026). |
| `liczba_notek_serii(n)` | Ile notek najwyzej prosi seria lekka: 2-6, zawsze nasza liczba (kotwica zaufania). |
| `losowa_postawa()` | Ktora postawa dla TEGO komentarza. Wagi, nie rownomiernie. |
| `losowe_otwarcie()` | — |
| `losowa_dlugosc()` | Ile slow ma miec ta konkretna wypowiedz. |
| `losowy_ksztalt_mysli()` | Ktory ksztalt dostaje ta MYSL. Losowany, bo wybor zbiega do stalej. |
| `rampa_aktywnosci(dzien)` | Stopien rampy na dany dzien (`YYYY-MM-DD`): `(follow, subskrypcje, widelki komentarzy)`. |
| `normy_dzienne()` | Ile czego POWINNO wychodzic dziennie — srodek widelek. |
| `_cisza_z_hasza(dzien)` *(wewn.)* | — |
| `cichy_dzien(kiedy)` | Czy dzis nie nadajemy. Ta sama odpowiedz przez caly dzien. |
| `timeout_for(max_tokens)` | Termin w sekundach, który realnie pokrywa podany sufit tokenów. |
| `_w_darmowym_tescie()` *(wewn.)* | Czy uruchomiony program to test, ktory NIE MA prawa placic. |
| `pod_produkcyjnymi_danymi(sciezka)` | Czy ta sciezka lezy w PRAWDZIWYM katalogu danych (takze w podkatalogu). |
| `_moduly_projektu()` *(wewn.)* | Zaimportowane moduly z `agent-v2/`, bez samych testow. |
| `uzyj_katalogu_danych(katalog, utworz)` | Przestawia `DATA_DIR` I KOMPLET sciezek z niego policzonych. |
| `przywroc_katalog_danych(zdjecie)` | Cofa `uzyj_katalogu_danych`. Bez tego nastepny test dziedziczy podmiane. |
| `finaly_dostepne(card)` | Zakonczenia, ktore TA karta uniesie. Bez karty — wszystkie. |
| `losowy_ruch_koncowy(card, glebokosc)` | Czym konczy sie TEN artykul — z tego, co material uniesie. |
| `losowa_liczba_paraleli(glebokosc)` | Ile paraleli w drugim akcie. Krotki artykul nigdy nie bierze trzech. |
| `losowe_generatory(ile)` | Ktore wzorce w tym przebiegu. Ten sam generator dwa dni z rzedu daje |
| `co_teraz_w_reku(kiedy)` | Rzeczy, ktorych czytelnik dotyka wlasnie teraz. |

### `statystyki.py` — co przyniosła każda pozycja: wejścia, reakcje, subskrypcje

795 wierszy, 16 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_liczba(x)` *(wewn.)* | Cokolwiek z API -> int. Nigdy nie rzuca. |
| `_karty(dane)` *(wewn.)* | `cards` -> {cardId: karta}. Odporne na `cards` = None i wpisy bez id. |
| `_pozycje(karta)` *(wewn.)* | `items` listCarda -> {tytul: liczba}, w kolejnosci z API. |
| `_suma(karta)` *(wewn.)* | Liczba zbiorcza z karty: `value`, `count`, `total`, naglowek, suma pozycji. |
| `_naglowki(karta)` *(wewn.)* | `headers` karty -> {tytul z malych liter: liczba}. |
| `_kto_sie_zapisal(karta)` *(wewn.)* | Imiona ludzi z karty `new_subscribers`, w kolejnosci z API. |
| `_krzywa(karta)` *(wewn.)* | Z `impressions.graphData` — wejscia po 24 i 48 h ORAZ wzorzec konta. |
| `z_kart(dane)` | Odpowiedz `/api/v1/note_stats/c-{ID}` -> plaski rekord o stalych kluczach. |
| `_plik()` *(wewn.)* | Sciezka liczona przy KAZDYM wywolaniu, nie raz przy imporcie. |
| `zapisz(rodzaj, identyfikator, rekord, tekst)` | Dopisuje JEDEN pomiar. Nigdy nie przerywa dzialania agenta. |
| `wczytaj(rodzaj)` | Wszystkie pomiary z pliku, w kolejnosci zapisu. Uszkodzone linie pomija. |
| `najnowsze_per_pozycja(rodzaj)` | {identyfikator: ostatni pomiar}. To sie czyta przy raporcie. |
| `po_godzinach(rodzaj, godzin)` | Stan kazdej pozycji po TYLE SAMO czasu od pierwszego pomiaru. |
| `wynik_odbioru(wyswietlenia, odwiedziny, zapisy)` | 100 x (odwiedziny profilu + WAGA_ZAPISU x zapisy) / wyswietlenia. |
| `zapisy_przypisane(zrodla)` | {numer notki: zapisy}, ktore Substack sam przypisal tresci. |
| `podsumowanie(rodzaj)` | Sumy i srednie PO POZYCJACH, nie po pomiarach. |

### `bramki.py` — co może zatrzymać treść — wyliczone z drzewa składni, nie spisane z pamięci

258 wierszy, 7 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_zrodlo(nazwa)` *(wewn.)* | — |
| `_komentarz_nad(linie, nr, ile)` *(wewn.)* | Ostatnia linia komentarza nad wskazanym wierszem — zwykle uzasadnienie. |
| `_rodzic_funkcji(drzewo)` *(wewn.)* | Mapa: numer wiersza -> nazwa funkcji, w ktorej ten wiersz lezy. |
| `wstrzymania_publikacji(pelne)` | Kazde miejsce, ktore ustawia `safe_to_post` na falsz. |
| `warunki_przed_wystawieniem(pelne)` | Kazde wystawienie tresci i warunki, pod ktorymi stoi. |
| `przerwania_w_petlach()` | `continue` i `return` w petlach po kandydatach — czyli „ten odpada". |
| `raport(pelne)` | — |

### `raport_statystyk.py` — te same dane w tabeli dla człowieka

622 wierszy, 11 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_skrot(tekst, ile)` *(wewn.)* | — |
| `_mediana(liczby)` *(wewn.)* | — |
| `dwie_epoki(najnowsze)` | Epoka AI osobno, epoka ukrytych systemow osobno. |
| `wzrost_konta()` | Ilu nas czyta i czy tego przybywa. |
| `komu_sie_pokazujemy()` | Ile zasiegu idzie do OBCYCH, a ile do wlasnych czytelnikow. |
| `kto_przyszedl()` | Imiennie: kto sie zapisal i z ktorej pozycji. |
| `lepsze_od_sredniej()` | Ktora pozycja pobila NASZA WLASNA srednia — panel podaje wzorzec sam. |
| `koszt_wobec_wyniku()` | Ile kosztuje jedna pozycja i co za to przychodzi — w jednej tabeli. |
| `_pozycje_w_okresie(od, do_)` *(wewn.)* | Ile pozycji kazdego rodzaju powstalo miedzy tymi datami (dziennik). |
| `zrodla_zapisow()` | SKAD NAPRAWDE przyszli ludzie — wlasne przypisanie Substacka. |
| `main()` | — |

### `korpus_kanalow.py` — o czym mówi się w tym tygodniu — zaczyn tematów, nigdy źródło

1149 wierszy, 25 funkcji na poziomie modułu, 1 klas

| funkcja | co robi |
|---|---|
| `styk_wpisu(kanal, tytul)` | Styk jednego wpisu korpusu: ze zrodla, a przy zrodle mieszanym z tytulu. |
| `o_ai(e)` | Czy wpis feedu dotyczy AI — po tytule i poczatku opisu (RSS albo Atom). |
| `oczysc(tytul)` | Zdejmuje obietnice, zostawia zdarzenie. |
| `_pole(e, nazwa)` *(wewn.)* | Tresc pola wpisu, obojetnie czy feed jest Atomem czy RSS-em 2.0. |
| `_data_wpisu(e)` *(wewn.)* | Data wpisu jako RRRR-MM-DD. Atom daje ISO, RSS 2.0 format RFC 822. |
| `_link_wpisu(e)` *(wewn.)* | Adres wpisu. W Atomie w atrybucie `href`, w RSS-ie w tresci znacznika. |
| `przetworz(wpisy)` | (nazwa_kanalu, element) -> kandydaci. Czysta funkcja, testowalna. |
| `_rdzen(temat)` *(wewn.)* | Slowa nosne tytulu — do porownywania, czy dwa kanaly mowia o tym samym. |
| `_numer_wersji(slowo)` *(wewn.)* | Czy token wyglada na numer wydania: ma cyfre i nie jest rokiem. |
| `klucze_wersji(tekst, tylko_z_rodzina)` | Klucze wersji z tekstu: „gemini 3.8", „gpt-6" albo sam „3.8", gdy rodziny brak. |
| `pamiec_wersji(korpus, dodatkowe)` | {klucz wersji: najwczesniejszy dzien, w ktorym go widzielismy}. Trwala. |
| `wielkie_wydarzenia(korpus, min_kanalow, min_wspolnych, swiezosc_dni, min_kanalow_premiery, wersje_widziane)` | Rzeczy, o ktorych mowi NARAZ kilka roznych kanalow. |
| `_zapisz_zdrowie(stan)` *(wewn.)* | Dopisuje wynik tego pobrania do stanu zrodel. Nigdy nie podnosi wyjatku. |
| `zle_zrodla()` | (zrodlo, co z nim nie tak) — nie odpowiada od kilku pobran z rzedu albo |
| `_plik_przerw()` *(wewn.)* | — |
| `_wczytaj_przerwy()` *(wewn.)* | — |
| `_zapisz_przerwy(dane)` *(wewn.)* | — |
| `_kanaly_na_przerwie()` *(wewn.)* | — |
| `_zapisz_porazke(nazwa)` *(wewn.)* | — |
| `_plik_tresci()` *(wewn.)* | — |
| `_wczytaj_tresci()` *(wewn.)* | — |
| `_zapamietaj_tresc(nazwa, xml)` *(wewn.)* | Odklada surowa odpowiedz zrodla, zeby przezyla jego zla godzine. |
| `_tresc_z_zapasu(nazwa)` *(wewn.)* | Ostatnia udana odpowiedz tego zrodla, jesli nie jest starsza niz doba. |
| `_zapisz_sukces(nazwa)` *(wewn.)* | Kanal, ktory oddal material, zaczyna liczenie od zera. |
| `korpus_kanalow(ile)` | — |

### `tresc_zrodel.py` — treść źródeł z korpusu pobrana za darmo — spiżarnia przed zakupami

344 wierszy, 10 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_styk(w)` *(wewn.)* | — |
| `_na_tekst(surowy)` *(wewn.)* | HTML na czysty tekst. Prymitywnie i celowo. |
| `_warto(tekst)` *(wewn.)* | Czy z tej strony jest co czytac. |
| `kolejnosc_ludzi(wpisy, styki_w_banku)` | Wpisy spoza branzy w kolejnosci, w jakiej spizarnia ma je probowac. |
| `tresci_zrodel(wpisy, ile, znakow, styki_w_banku, wg_radaru)` | Pobiera tresc `ile` nadajacych sie wpisow korpusu — z kwota, patrz wyzej. |
| `_podziel_po_wieku(wpisy)` *(wewn.)* | (swieze, starsze) wzgledem `config.MAKS_WIEK_SPIZARNI_DNI`, w kolejnosci |
| `sklad(gotowe)` | Jedna linia do logu: ile tekstow, z ilu zrodel, jakie styki. |
| `blok_do_promptu(wpisy, ile, styki_w_banku, wg_radaru)` | Tresci zrodel gotowe do wklejenia w prompt skauta. |
| `ostatnie_tresci()` | Teksty ostatnio pobranej spizarni — `stages.styk_ze_zrodla` bierze z nich |
| `wyczysc_zapas()` | Do testow — zapas procesowy nie moze przeciekac miedzy przypadkami. |

### `radar.py` — radar ciekawości — świeże nagłówki ustawione od najciekawszej historii, warianty jednej sprawy razem

229 wierszy, 4 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_swieze(korpus)` *(wewn.)* | Wpisy z okna swiezosci spizarni, ktore da sie pobrac, bez juz opisanych. |
| `przyklady_odbioru(ile, min_wyswietlen)` | (najlepsze, najslabsze) notki konta po 72 h — ta sama miara co sedzia banku. |
| `uporzadkuj(korpus, conn, run_id)` | Korpus ustawiony od najciekawszej historii — albo `[]`, gdy radar nie dziala. |
| `wyczysc_zapas()` | Do testow — zapas procesowy nie moze przeciekac miedzy przypadkami. |

### `glebia.py` — karta głębi — liczby, dokument pierwotny i odpowiedź z pełnego tekstu źródła, każdy cytat sprawdzony kodem

211 wierszy, 8 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_norm(tekst)` *(wewn.)* | — |
| `_w_tekscie(cytat, *teksty)` *(wewn.)* | Czy cytat NAPRAWDE stoi w ktoryms z pobranych tekstow (po ujednoliceniu |
| `_host(url)` *(wewn.)* | — |
| `linki_pierwotne(html, adres, ile)` | Adresy dokumentow pierwotnych ze strony — bez linkow do samej siebie. |
| `_pobierz(url)` *(wewn.)* | (html, tekst) albo ("", "") — nigdy wyjatek. |
| `karta_glebi(fakt, conn, run_id)` | Karta glebi dla faktu albo `None`. Nigdy nie podnosi wyjatku. |
| `_znakow_spizarni()` *(wewn.)* | — |
| `dla_weryfikatora(karta)` | Cytaty z karty w postaci wierszy rekordu dla weryfikatora faktow. |

### `sledztwo.py` — śledztwo — wybór największej historii, rdzeń (sedno) i kąty serii z jednej tabeli KATY, uczciwy hak sprawdzany kodem, poziom tematu (liczba notek), bramka nowości i kolejka notek

3914 wierszy, 161 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_teraz()` *(wewn.)* | — |
| `_host(url)` *(wewn.)* | — |
| `_klucz(url)` *(wewn.)* | — |
| `historie(korpus, conn, run_id, ile)` | Grupy naglowkow z radaru: najlepszy naglowek na poczatku, potem warianty. |
| `wielkie_historie(korpus, conn, run_id, ile)` | Najwieksze historie z korpusu ostatnich `DNI_WIELKICH` dni — niezaleznie od radaru. |
| `popularne_hn(dni, min_punktow, http)` | Najpopularniejsze watki AI z Hacker News z ostatnich dni — jako pozycje korpusu. |
| `_archiwum_substack(host, ile)` *(wewn.)* | Najnowsze wpisy publicznego archiwum Substacka (tytul, data, reakcje...). Awaria = pusta lista. |
| `_nazwa_publikacji(host)` *(wewn.)* | Nazwa publikacji z adresu: `newsletter.semianalysis.com` -> semianalysis, `thezvi.substack.com` -> thezvi. |
| `popularne_substack(dni, min_przebicie, min_reakcji, maks, archiwum)` | Przebicia z ostatnich `dni` w czolowych AI-Substackach jako pozycje korpusu (z `sygnal` i `przebicie`). |
| `scal_historie(radarowe, wielkie)` | Radar + detektor duzych historii bez dubli: historia detektora, ktora dzieli adres |
| `zrodla_historii(h)` | Adresy historii do pobrania, w ksztalcie `stages.fetch` — bez powtorek. |
| `_rekordy(dni)` *(wewn.)* | — |
| `ile_sledztw(dni)` | Ile SLEDZTW w oknie — bez wpisow `oznacz_artykul`. |
| `ile_artykulow(dni)` | — |
| `zasieg_historii(h)` | Ilu niezaleznych wydawcow mowi o historii: serwisy (hosty) plus osobne kanaly |
| `_slowa_tytulu(tytul)` *(wewn.)* | — |
| `_ten_sam_tytul(a, b)` *(wewn.)* | Ten sam tekst pod dwoma hostami: oba tytuly maja co najmniej 5 znaczacych slow i 80% |
| `ocena_historii(h, min_serwisow, min_zasiegu)` | Czy te historie warto badac: dosc niezaleznych zrodel i jeszcze nie badana. |
| `kategorie_historii(historie, conn, run_id)` | {miejsce: {"kategoria", "zapytanie"}} dla historii — jedno tanie wywolanie. |
| `_spor(x)` *(wewn.)* | Ocena sporu 0-2 od modelu; wszystko inne (brak, tekst, spoza zakresu) = 1, czyli bez wplywu na wynik. |
| `ostatnie_kategorie(ile)` | Kategorie ostatnich `ile` sledztw (najnowsze na koncu) — do kary za powtorke. |
| `dolacz_z_korpusu(h, korpus, klucze)` | Dopisuje do historii naglowki z korpusu (ostatnie `DNI_DOLACZANIA` dni), ktore |
| `nazwy_wlasne(klucze)` | Tylko wyrozniajace nazwy: z wielka litera albo cyfra, min. 3 znaki, spoza `OGOLNE_KLUCZE`. |
| `wybierz_historie(historie, conn, run_id, korpus)` | Najwieksza historia, ktora przejdzie bramke: (wybrana albo None, ranking). |
| `typ_sledztwa(kategoria)` | „premiera" dla premiery modelu, inaczej zwykle „sledztwo" (`ZESTAWY_KATOW`). |
| `_bez_html(tekst)` *(wewn.)* | — |
| `glosy_hn(zapytanie, dni, http, klucze)` | Najwieksze watki Hacker News o tej sprawie z ostatnich `dni` jako dokumenty korpusu. |
| `cennik_openrouter(zapytanie, http, ile)` | Ceny i okno kontekstu modeli pasujacych do zapytania — jako dokument korpusu. |
| `fakt_z_historii(h)` | Historia w ksztalcie faktu, ktory przyjmuje `artykul_z_puli.temat_z_faktu`. |
| `_jedna_linia(x)` *(wewn.)* | — |
| `_przerywaja()` *(wewn.)* | Wyjatki, ktore przepuszczamy z kazdego etapu (budzet, wylacznik) — patrz |
| `_json_odpowiedzi(purpose, surowe, ksztalt, conn, run_id)` *(wewn.)* | JSON z odpowiedzi modelu, a gdy go nie ma — jedna proba `llm.ratuj_json` (25.10.2026, |
| `_bez_liczb(x)` *(wewn.)* | Proza bez liczb — sedno i plan nie moga przenosic niesprawdzonych liczb do pisarza |
| `_przytnij(x, dl)` *(wewn.)* | — |
| `_klasa(c)` *(wewn.)* | Klasa zrodla twierdzenia nadana kodem (`stages.sprawdz_karte`, spec §6). |
| `_rodzaj_twierdzenia(c)` *(wewn.)* | — |
| `_zweryfikowane(c)` *(wewn.)* | Twierdzenie karty sprawdzone kodem. `sprawdz_karte` przenosi niesprawdzone do |
| `_twierdzenia(card)` *(wewn.)* | — |
| `_plan_tekstem(plan)` *(wewn.)* | Plan redaktora w prozie dla katow: pytania, oba przypadki wielkiego pytania, rdzen AI, |
| `_twierdzenie_tekstem(i, c, dl_dowodu)` *(wewn.)* | — |
| `_karta_do_promptu(card, limit)` *(wewn.)* | Karta dla planisty katow i oceny nowosci (spec §9 pkt 6). |
| `_znaczniki(tekst)` *(wewn.)* | Daty (miesiac + dzien albo sam miesiac) i liczby z tekstu, w jednej postaci. |
| `w_jednym_zrodle(ustalenie, teksty)` | Adres zrodla, ktore samo zawiera wszystkie daty i liczby ustalenia, albo pusto. |
| `_norm_cytatu(t)` *(wewn.)* | — |
| `_cytat_w_zrodlach(cytat, teksty, twierdzenia)` *(wewn.)* | — |
| `_nowosc_raz(conn, run_id, card, h, teksty_zrodel, twierdzenia)` *(wewn.)* | Jeden przebieg oceny nowosci z bramkami kodu. Nigdy nie podnosi wyjatku (poza budzetem). |
| `nowosc(conn, run_id, card, h, teksty_zrodel)` | Czy laczenie zrodel ustalilo cos, czego nie mowi zadne z nich. |
| `_wielkosc(h)` *(wewn.)* | (W, najwiecej punktow Hacker News) — spec §5 „Story size": W = wydawcy + jednostki uwagi. |
| `_ksiega(dossier)` *(wewn.)* | — |
| `_status(e)` *(wewn.)* | — |
| `_odpowiedziane(dossier)` *(wewn.)* | Pytania ksiegi z odpowiedzia (answered/partial) o ROZNYCH rdzeniach: dwa pytania, ktorym |
| `_glosy_karty(card)` *(wewn.)* | Podpisane glosy ludzi z karty: osobna lista glosow (`voices`/`glosy`) plus twierdzenia |
| `poziom_tematu(h, card, dossier)` | Ile notek uniesie temat — regula poziomu (spec §5 „Number of notes"), zamiast `ile_katow`. |
| `ile_katow(h, card)` | Zgodnosc ze starym przebiegiem: `poziom_tematu(...)["n_max"]` bez ksiegi. |
| `temat_na_artykul(h, card, nowe, przes, poziom, dossier)` | Czy sledztwo uniesie artykul — regula rozmiaru (spec §5 „Article-size rule") bez wieku |
| `pelny_obraz(card, min_twierdzen, min_serwisow)` | Czy karta daje czytelnikowi pelny obraz historii: dosc potwierdzonych |
| `_oczysc(slowo)` *(wewn.)* | Slowo bez interpunkcji na brzegach i bez dopelniacza „'s"; srodek („K3.1", „8,675") zostaje. |
| `_slowa(tekst)` *(wewn.)* | — |
| `_kanon(v)` *(wewn.)* | — |
| `_jest_wielka(s)` *(wewn.)* | — |
| `_litery_i_cyfry(s)` *(wewn.)* | — |
| `_jest_liczba(s)` *(wewn.)* | — |
| `_dziesiatki(m)` *(wewn.)* | „twenty-five" -> 25. |
| `_liczby_slow(slowa, nazwy)` *(wewn.)* | Liczby tekstu po normalizacji (spec §4 pkt 2): (postac kanoniczna, indeks slowa). |
| `_liczby(tekst)` *(wewn.)* | — |
| `_indeksy_nazw(czyste, tekst_dowodow, encje)` *(wewn.)* | Indeksy liczb, ktore sa czescia nazwy (wersji): spec §4 pkt 2 „version tokens from the |
| `_encje_linii(czyste, nazwy, tekst_dowodow)` *(wewn.)* | Encje nazwane w linii: ciagi slow z wielkiej litery, nazw z cyframi („K3.1") i wersji |
| `_encja_w(tokeny, tekst)` *(wewn.)* | Czy encja stoi w tekscie: wszystkie jej slowa albo — dla nazwy z wersja — wszystkie poza |
| `_zdanie_ma_encje(zdanie)` *(wewn.)* | — |
| `_zdania(tekst)` *(wewn.)* | — |
| `_slug(url)` *(wewn.)* | — |
| `_zrodla_twierdzenia(c)` *(wewn.)* | Slowa, ktorymi linia moze nazwac zrodlo: etykieta hosta („artificialanalysis", „kimi", |
| `_podpisane(tekst, c)` *(wewn.)* | — |
| `_wymaga_podpisu(c, hosty_szczegolu)` *(wewn.)* | Powod, dla ktorego linia musi nazwac zrodlo (spec §4 pkt 5), albo pusto: twierdzenie |
| `_porownania(czyste)` *(wewn.)* | — |
| `_glosa_przy(tekst, m)` *(wewn.)* | Glosa w zasiegu 12 slow za terminem (nawias, myslnik, dwukropek, dopowiedzenie) albo |
| `_zargon_bez_glosy(tekst)` *(wewn.)* | — |
| `_powszechny(linia, naglowki, encje)` *(wewn.)* | Kotwica haka stoi w co najmniej dwoch naglowkach (spec §4 pkt 8): liczba haka w dwoch |
| `_slowa_tresci(t)` *(wewn.)* | — |
| `_nazwy_z_wersja(tekst)` *(wewn.)* | Nazwy z wersja z tekstu: „Claude Opus 5.5", „Terminal-Bench 4.0", „Kimi K3.1 Pro", „GPT-6". |
| `_encje_z_karty(card, h)` *(wewn.)* | Lista encji sledztwa: nazwy wlasne historii plus nazwy z wersja z twierdzen karty |
| `sprawdz_linie(linia, fakty, kontekst)` | Kontrakt uczciwego haka (spec §4 pkt 1-9): lista zlamanych regul, pusta = OK. |
| `_bez_cytatow(tekst)` *(wewn.)* | — |
| `_pierwsza_osoba(tekst)` *(wewn.)* | „I/my/me" poza cytatami, z pominieciem liczb rzymskich („Type I", „Phase I"). |
| `_chwyt_otwarcia(tekst)` *(wewn.)* | — |
| `_zglosowany(tekst, term)` *(wewn.)* | Termin AI objasniony gdziekolwiek w notce: „A token is...", „tokens (...)", „tokens — ...". |
| `_zaczyna_od(tekst, linia)` *(wewn.)* | — |
| `sprawdz_notke(tekst, fakty, kontekst)` | Bramka gotowej notki serii (spec §9 pkt 7, §5 „Angle choice"). Pusta lista = OK. |
| `pierwsze_zdanie(tekst)` | Pierwsze zdanie notki — do logu bramki, gdy kat poszedl bez stalej linii (wariant W). |
| `_hipotezy_do_promptu(dossier)` *(wewn.)* | — |
| `_katy_do_promptu()` *(wewn.)* | — |
| `_ksiega_do_promptu(dossier)` *(wewn.)* | — |
| `_glosy_do_promptu(card)` *(wewn.)* | — |
| `_ramy_do_promptu(h)` *(wewn.)* | — |
| `_odbior_do_promptu(ile)` *(wewn.)* | Tabela odbioru naszych notek serii (spec §4: „top 5 and bottom 5 series notes"): przyrost = |
| `_numery(x, ile_twierdzen)` *(wewn.)* | — |
| `_sprawdzian(x)` *(wewn.)* | — |
| `_sedno(surowe, ile_twierdzen)` *(wewn.)* | Sedno z odpowiedzi planisty i bledy, ktore ida do rundy zwrotnej (spec §4 „Quintessence"). |
| `_ustalenia(surowe, ile_twierdzen, artykulowy)` *(wewn.)* | — |
| `_kat_z_odpowiedzi(p, idx, twierdzenia)` *(wewn.)* | — |
| `_analiza(kat)` *(wewn.)* | — |
| `_powod_odrzucenia(kat, statusy)` *(wewn.)* | Powod odrzucenia kata przez kod (po angielsku — idzie do rundy zwrotnej) albo pusto. |
| `_ten_sam_punkt(conn, run_id, kandydaci, zarezerwowane, opublikowane)` *(wewn.)* | {idx kata: powod} — katy, ktore powtarzaja punkt innego kata serii, ustalenia zarezerwowanego |
| `_sila(kat)` *(wewn.)* | — |
| `_wybierz(pula, n, wymagania)` *(wewn.)* | N katow z puli wedlug regul skladu (spec §5 „Angle choice"): prowadzacy (fakt), potem |
| `_uloz_serie(wybrane)` *(wewn.)* | Kolejnosc publikacji (spec §5 „Order and pacing"): prowadzacy pierwszy; werdykt drugi |
| `_plan_dla_katow(card, plan)` *(wewn.)* | Karta z planem dla katow. Przebieg wklada `sledztwo_plan.plan_do_kart(plan)` do |
| `_wywolaj_planiste(conn, run_id, prompt, cel)` *(wewn.)* | (dane JSON albo None, cel, ktory odpowiedzial, surowa odpowiedz). Odmowa albo uciecie Opusa |
| `_ocen_odpowiedz(conn, run_id, dane, card, dossier, h, ile, artykulowy, opublikowane, naglowki)` *(wewn.)* | Bramki kodu na odpowiedzi planisty: pola katow, ksiega, rdzenie, ustalenia, powtorki punktu, |
| `_runda_zwrotna(wynik)` *(wewn.)* | — |
| `_napraw_naglowek(conn, run_id, kat, bledy)` *(wewn.)* | Jedna naprawa pierwszego zdania tanim modelem (spec §4 pkt 9). Pusto przy awarii. |
| `przeslania(conn, run_id, card, dossier, h, typ, ile, artykulowy, plan)` | Seria notek o jednej historii (spec §4, §5 „Angle choice", „Order and pacing", §9 pkt 7 i 12). |
| `_bramka_hakow(conn, run_id, seria, wynik, card, h, naglowki)` *(wewn.)* | Pierwsze zdanie kazdego kata przez kontrakt haka, w kolejnosci serii; zbudowanie wyjscia. |
| `ile_notek_lekko(card)` | Ile notek uniesie temat: z bogactwa karty, nie z reguly o poziomach. Malo faktow -> 2-3 notki. |
| `_fakty_do_promptu(card, etykieta)` *(wewn.)* | Numerowane fakty karty do promptu. `etykieta(i, c)` zastepuje domyslny host (prompt tezy drukuje klucz wydawcy, |
| `_ostatnie_do_promptu(ile)` *(wewn.)* | — |
| `ile_rozkmin(dni)` | Ile serii rozkminy w oknie (rekord niesie `rozkmina: true`). |
| `uwagi_czytelnikow(dni, maks)` | Najswiezsze tresciwe uwagi czytelnikow jako pozycje korpusu rozkminy; pusta lista, gdy pliku nie ma. Nigdy nie rzuca. |
| `rozkmina_historia(korpus, conn, run_id)` | Pseudo-historia z przeczuc albo None, gdy nic nie skloniło do myslenia. Nigdy nie podnosi wyjatku poza |
| `_bez_powtorek(conn, run_id, notki)` *(wewn.)* | Jedno tanie wywolanie redaktora: notki, ktore powtarzaja teze innej, odpadaja (nigdy pierwsza, |
| `_tytul_do_serii(h)` *(wewn.)* | Tytul historii dla promptu serii; przy rozkminie dochodza NASZE przeczucia (nie fakty) jako ziarna. |
| `_nieustalone_do_serii(card)` *(wewn.)* | Co zrodla zostawily nieustalone, co przeczy twierdzeniom i przeczuciom, i co jest watpliwe — dla pisarza serii. |
| `seria_lekka(conn, run_id, card, h, typ, ile)` | Seria notek JEDNYM wywolaniem: [{rodzaj, tekst, wniosek, fakty, wiedza, lead, ...}] — gotowe teksty |
| `_domena(url)` *(wewn.)* | Klucz wydawcy adresu albo pusty ciag, gdy adres nie jest wydawca. Domena rejestrowana (example.co.uk, nie |
| `_slowa_porownania(tekst)` *(wewn.)* | — |
| `_ten_sam_fragment(a, b)` *(wewn.)* | Ten sam tekst pod dwoma hostami (przedruk depeszy): co najmniej 6 znaczacych slow i 85% mniejszego zbioru w wiekszym. |
| `_rejestr_urzedowy(url)` *(wewn.)* | Rejestr, urzad albo repozytorium prac (sec.gov, arxiv.org): dokument pierwotny, ale NIE strona interesowanej firmy. |
| `_glos_lub_cennik(c)` *(wewn.)* | — |
| `_strona_aktora(c)` *(wewn.)* | Twierdzenie interesowanej strony: jej wlasne slowa (VENDOR_CLAIM) albo dokument pierwotny jej domeny (klasa PRIMARY |
| `_klucze_wydawcow(fakty)` *(wewn.)* | Klucz niezaleznego wydawcy kazdego faktu (rownolegle do `fakty`; pusty = nie jest wydawca: glos, wpis cennika, |
| `wydawcy_niezalezni(fakty)` | Posortowane klucze NIEZALEZNYCH wydawcow podanych faktow (w teze: fakty ZA): bez glosow, cennikow i agregatorow, |
| `_etykieta_klucza(k)` *(wewn.)* | Co prompt tezy drukuje przy fakcie: klucz wydawcy z kodu. |
| `_mysli_do_tezy(stan)` *(wewn.)* | Nasze notatki do wyboru tezy: przeczucia rozkminy i pierwsze zdania notek serii (nasze myslenie, nie fakty). |
| `_tekst_zastrzezenia(x)` *(wewn.)* | — |
| `zastrzezenia_karty(card)` | Nieustalone, sprzecznosci i watpliwosci karty jako (lista, numer w liscie, tekst), po kilka z kazdej listy. Model |
| `_zastrzezenia_do_promptu(zastrz)` *(wewn.)* | — |
| `oczysc_teze(dane, tw, zastrz)` | Teza z odpowiedzi modelu po kontroli kodu albo None: numery z karty, co najmniej `MIN_FAKTOW_POD_TEZA` faktow ZA |
| `teza_artykulu(conn, run_id, stan)` | Teza artykulu tygodnia dla zapisanego stanu lekkiego sledztwa albo rozkminy; None, gdy karta nie niesie tezy z dwoma |
| `zapisz_sledztwo(rekord)` | Jedna linia na sledztwo — pamiec dla bramki i limitow. Nigdy nie wywala. |
| `oznacz_artykul(run_id)` | Artykul ze sledztwa z tego przebiegu wyszedl — liczy sie do limitu tygodnia. |
| `_kolejka()` *(wewn.)* | — |
| `_zapisz_kolejke(kolejka)` *(wewn.)* | — |
| `_na_dobe(h)` *(wewn.)* | — |
| `dodaj_do_kolejki(lista, h, card, run_id, poziom)` | Katy do kolejki notek, kazdy wazny `WAZNOSC_PRZESLANIA_DNI` dni. Oddaje, ile weszlo. |
| `_notki_dziennika()` *(wewn.)* | Opublikowane notki z dziennika (rodzaj notka, udane), w kolejnosci zapisu. |
| `_wydane_przeslania()` *(wewn.)* | (identyfikatory juz opublikowanych, ile wyszlo dzis). |
| `_do_wydania(p, teraz_iso, wydane)` *(wewn.)* | — |
| `czekajace_przeslania()` | Ile przeslan czeka na notke: wazne, jeszcze nie wydane i nie pominiete po probach. |
| `_objasniona(tekst, encja)` *(wewn.)* | Czy tekst OBJASNIA encje (dopowiedzenie po nazwie: „X (a ...)", „X — a ...", „X, a/an ..."). |
| `_ma_klucz(tekst, klucze)` *(wewn.)* | — |
| `wez_przeslanie(promocja)` | Nastepne przeslanie do notki (jedno na przebieg pilnuje `stages.notki_dnia`), najstarsza |
| `oznacz_probe(przeslanie_id, powod)` | Notka z kata sie nie udala (bramka notki, wiernosc, weryfikacja) — `stages` wola to po |
| `_wczesniejsze_katy(p)` *(wewn.)* | Katy TEJ SAMEJ historii, ktore juz wyszly — przeslanie i hak kazdego. |
| `temat_dnia()` | Historia, ktorej katy wychodza teraz — kontekst dla notki MYSL w dzien serii. |
| `_rodzenstwo(p)` *(wewn.)* | Inne katy tej samej historii z tej samej serii (ten sam przebieg sledztwa). |
| `kontekst_notki(p)` | Kontekst bramki notki (`sprawdz_notke`) dla wpisu kolejki: linia kata, encje, teksty |
| `_kontekst_z(kontekst)` *(wewn.)* | Kontekst bramki notki z tego, co poda wolajacy: gotowy slownik, wpis kolejki albo material. |
| `material_notki(p)` | (fakt do dziennika i straznikow, material dla pisarza) z przeslania. |
| `tematy_obok(ile)` | Tytuly historii z rankingu ostatniego sledztwa POZA wybrana (rekord sledztwa ma pole |
| `klucze_serii()` | Nazwy wlasne historii, ktorych katy sa teraz w waznej kolejce — zakazane w MYSL |
| `opublikowane_katy(dni)` | Opublikowane notki serii i MYSL z ostatnich `dni` dni (z `dziennik.jsonl`): tekst notki |

### `sledztwo_plan.py` — plan redaktora śledztwa — 12 soczewek, pytania sprawdzane kodem (test podmiany), dokumenty pierwotne do znalezienia i starszy redaktor wskazujący luki

1284 wierszy, 61 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_system_planu()` *(wewn.)* | — |
| `_system_krytyka()` *(wewn.)* | — |
| `_tekst(x, n)` *(wewn.)* | — |
| `_norm(tok)` *(wewn.)* | — |
| `_jest_liczba(tok)` *(wewn.)* | — |
| `_liczba(tok)` *(wewn.)* | — |
| `_tokeny(tekst)` *(wewn.)* | (slowo, czy zaczyna zdanie) — poczatek zdania z wielkiej litery to nie nazwa. |
| `_nazwopodobny(tok, pierwszy)` *(wewn.)* | Czy slowo wyglada na nazwe: cyfra albo wielka litera w srodku (GPT-6, OpenAI), |
| `_mocny(tok)` *(wewn.)* | Nazwa nie do pomylenia ze zwyklym slowem: cyfra albo wielka litera w srodku. |
| `_slowa(tekst)` *(wewn.)* | Slowa tresci (bez slow bez tresci), liczby w jednej postaci — do porownan wprost. |
| `_wzor(tekst, klucze)` *(wewn.)* | Pytanie po PODMIANIE: nazwy (klucze historii, slowa z wielkiej litery, cyfry) |
| `_jaccard(a, b)` *(wewn.)* | — |
| `_bez_cyfr(tekst)` *(wewn.)* | Proza planu bez liczb (spec §3 ostatni akapit): liczby z planu pochodza z naglowkow, |
| `_bezpieczenstwo(h)` *(wewn.)* | — |
| `_typ_dla_modelu(typ, bezp)` *(wewn.)* | — |
| `_nazwa_historii(h)` *(wewn.)* | — |
| `_nie_pobieramy(conn)` *(wewn.)* | Hosty, ktorych nie pobieramy — plan ma wskazac `gdzie` osiagalne (spec §3 regula 3). |
| `_naglowki(h)` *(wewn.)* | — |
| `_ledes(ledes)` *(wewn.)* | Poczatki DWOCH NAJDLUZSZYCH zrodel. Dlugosc z pola `dlugosc` (pelny tekst zrodla), |
| `_linie_soczewek()` *(wewn.)* | Opis kazdej soczewki tak, jak widzi go model — prosto z `prompts/plan_sledztwa.md`. |
| `_wzory_szablonow()` *(wewn.)* | — |
| `_poprzednie_plany(run_id, ile)` *(wewn.)* | Szesc ostatnich planow z `sledztwa.jsonl` (pole `plan_pytania` rekordu sledztwa). |
| `_klucze_tokeny(klucze)` *(wewn.)* | — |
| `_kontekst(h, pytanie, ledes, run_id, dodatkowe, poprzednie)` *(wewn.)* | Wszystko, co walidacja wie o historii: jej nazwy, liczby, szablony i poprzednie plany. |
| `_liczba_wyrozniajaca(tok)` *(wewn.)* | Liczba, ktora cos mowi o tej historii: z ulamkiem, procentem, waluta albo co najmniej |
| `_nazywa_historie(q, kont)` *(wewn.)* | Czy pytanie nazywa aktora, produkt albo liczbe TEJ historii (spec §3 regula 2). |
| `_ma_wyrozniajace(q, kont)` *(wewn.)* | — |
| `_zapytanie(tekst, q, kont)` *(wewn.)* | 3-8 slow do wyszukiwarki; bez nazwy historii dostaje ja na poczatek — zapytanie |
| `_soczewka(x)` *(wewn.)* | — |
| `_pytanie_z_modelu(p, i)` *(wewn.)* | — |
| `_powod_odrzucenia(p, kont, juz, z_poprzednimi)` *(wewn.)* | Pusto = pytanie dobre; inaczej powod odrzucenia (do logu i raportu). |
| `_wielkie(x)` *(wewn.)* | — |
| `_smaczek(x)` *(wewn.)* | — |
| `_terminy(x)` *(wewn.)* | Daty ze sprawdzalnym zdarzeniem. Data idzie dalej TYLKO z przebiegu, ktory ja |
| `_dokumenty(x, kont, odrzucone)` *(wewn.)* | — |
| `_waliduj_plan(dane, kont)` *(wewn.)* | Walidacja planu KODEM (spec §2 etap 7, §3 reguly 1-7) — prosba w prompcie nie jest bramka. |
| `_wymaga_ponowienia(w)` *(wewn.)* | — |
| `_ocena(w)` *(wewn.)* | Lepsza z dwoch prob: najpierw prog pytan, potem wymagane soczewki, liczba soczewek. |
| `_uloz(pytania)` *(wewn.)* | Kolejnosc wagi (przy remisie kolejnosc modelu), cztery pierwsze z waga 1, numery Q1.. |
| `_pytania_stale(kont, pokryte, ile_juz)` *(wewn.)* | Pytania stale dla soczewek, ktorych nie pokryly dobre pytania modelu — wymagane |
| `_dokumenty_stale(typ, kont)` *(wewn.)* | Rekordy, ktore musza istniec za historia danego typu (spec §6 „Primary documents"). |
| `_json_albo_ratunek(cel, surowe, ksztalt, conn, run_id)` *(wewn.)* | Obiekt JSON z odpowiedzi; proza zamiast JSON-u -> `llm.ratuj_json` (odzyskuje to, |
| `_proba_planu(conn, run_id, zapas, prompt)` *(wewn.)* | Jedno wywolanie planu: Sonnet 5.5 albo (zapas) DeepSeek z mysleniem. |
| `_proba_krytyka(conn, run_id, zapas, prompt)` *(wewn.)* | Jedno wywolanie starszego redaktora: Sonnet 5.5 albo (zapas) DeepSeek z mysleniem. |
| `_opis_awarii(exc)` *(wewn.)* | — |
| `plan_sledztwa(conn, run_id, h, pytanie, ledes, typ)` | Plan redaktora sledczego przed badaniem (spec §2 etap 7, §3). |
| `_plan(conn, run_id, h, pytanie, ledes, typ)` *(wewn.)* | — |
| `_zloz(w, kont, h, typ, pytanie, proby, fallback, powod)` *(wewn.)* | — |
| `_plan_awaryjny(h, pytanie, typ, powod)` *(wewn.)* | Plan z samych pytan stalych, gdy padlo cos poza modelem (zle dane wejscia). |
| `_wypisz_plan(plan)` *(wewn.)* | — |
| `pytania_tekstem(pytania)` | Lista pytan do klasyfikacji i syntezy: '- [Q1|NEW] ...?' w kolejnosci wagi |
| `plan_do_kart(plan)` | Co z planu idzie do katow (spec §3 ostatni akapit): pytania (id, soczewka, q), oba |
| `_wydatki_badania(conn, run_id)` *(wewn.)* | Ile zaplacilo badanie tego przebiegu (cele `research.PURPOSES`). |
| `_prog_badania()` *(wewn.)* | — |
| `_plan_do_krytyka(plan)` *(wewn.)* | — |
| `_ksiega_do_krytyka(ksiega)` *(wewn.)* | — |
| `_karta_do_krytyka(karta)` *(wewn.)* | — |
| `_teksty_ksiegi(ksiega)` *(wewn.)* | — |
| `_waliduj_krytyka(dane, kont, ksiega, plan)` *(wewn.)* | Pozycje starszego redaktora jako pytania ksiegi (waga 1, id K1..K3). |
| `krytyk(conn, run_id, h, plan, ksiega, karta)` | Starszy redaktor (spec §2 etap 11, §3 „Senior editor"). |
| `_krytyk(conn, run_id, h, plan, ksiega, karta)` *(wewn.)* | — |

### `spojnosc.py` — spójność notki serii z tym, co już wyszło — przy publikacji kod wybiera z dziennika z 21 dni powiązane notki, Flash wskazuje sprzeczności z cytatami, kod sprawdza cytaty dosłownie, Opus potwierdza (zapas: Flash), potwierdzona sprzeczność idzie do tej samej naprawy co obalony fakt i jest sprawdzana ponownie; nie jest bramką

389 wierszy, 15 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_norm(tekst)` *(wewn.)* | Tekst do porownan doslownych: male litery, zwykle cudzyslowy i myslniki, jedna spacja. |
| `_jedna_linia(tekst)` *(wewn.)* | — |
| `_liczby(tekst)` *(wewn.)* | Liczby z tekstu bez separatorow; jednocyfrowe odpadaja (numeracja, „1 of 5”). |
| `_slowa(tekst)` *(wewn.)* | — |
| `_czas(wartosc)` *(wewn.)* | — |
| `wczesniejsze_notki(tekst)` | Opublikowane notki z okna dni, najbardziej zwiazane z `tekst`, od najstarszej (E1, E2...). |
| `_cytat_w_tekscie(zrodlo, cytat)` *(wewn.)* | Cytat modelu, gdy stoi w `zrodlo` doslownie (z dokladnoscia do wielkosci liter, cudzyslowow |
| `material_z_audytu(audyt, kontekst)` | Material dla potwierdzenia: NAJPIERW to, co sprawdzenie w sieci powiedzialo o nowej notce |
| `_ta_sama_para(a, b)` *(wewn.)* | Ta sama sprzecznosc podana dwa razy: ta sama wczesniejsza notka i cytat nowej strony, ktory jest |
| `_wykryj(conn, run_id, tekst, kandydaci, dzis)` *(wewn.)* | (znaleziska z cytatami potwierdzonymi kodem, ile odrzucono za cytat spoza tekstu). |
| `_oceny(dane, ile)` *(wewn.)* | Oceny w kolejnosci par. Rzuca `ValueError`, gdy odpowiedz jest bezuzyteczna: brak listy `pairs`, |
| `_potwierdz(conn, run_id, tekst, znalezione, dowod, dzis)` *(wewn.)* | (oceny w kolejnosci znalezisk, kto ocenial: „opus” albo „zapas”). Rzuca, gdy zawiodly oba. |
| `sprawdz(conn, run_id, tekst, dowod)` | Wynik sprawdzenia `tekst` wobec dziennika. NIGDY nie rzuca, poza stanem konta (`PRZERYWAJA`). |
| `jako_zarzuty(sprzecznosci)` | Sprzecznosci w ksztalcie zarzutow sprawdzenia faktow — material dla `stages.napraw_obalone`. |
| `skrot(sp)` | Zapis do dziennika (`fc.spojnosc`): liczby i znaczniki plus, gdy cos znaleziono, krotkie |

### `odpowiadalnosc.py` — czy autor wpisu odpowiada komentującym — ocena z jego poprzednich wątków (artykuły; gdy ich brak — z wątku rozważanego wpisu) albo z samego wątku (notki), liczą się tylko komentarze starsze niż 6 h, publiczne API, cache na dysku, limity zapytań i czasu; cele o niskiej odpowiadalności idą na koniec kolejki (nie są wykluczane, część bez kary), niewiedza jest neutralna (E23)

326 wierszy, 22 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_pobierz(url)` *(wewn.)* | JSON z publicznego adresu albo None (kazdy blad, takze 403/404/429, to „nie wiem"). |
| `_czas(napis)` *(wewn.)* | — |
| `_dojrzaly(c, teraz, min_wiek_h)` *(wewn.)* | Czy komentarz mial juz czas na odpowiedz autora. Bez daty (albo bez ograniczenia) — tak. |
| `_wlasne_uchwyty()` *(wewn.)* | — |
| `_cudzy(c, uid_autorow)` *(wewn.)* | Komentarz od osoby spoza nas, kont siostrzanych i autora wpisu. |
| `_od_autora(c, uid_autorow)` *(wewn.)* | — |
| `policz_artykul(komentarze, uid_autorow)` | (komentarze 1. poziomu od innych, z nich z BEZPOSREDNIA odpowiedzia autora). |
| `_rozpakuj(x)` *(wewn.)* | Odpowiedzi w watku notki bywaja opakowane `{type, comment}`. |
| `policz_notke(watek)` | To samo dla watku notki (`reader/comment/<id>/replies`): galezie = komentarze 1. poziomu. |
| `_wynik(ile, odp, minimum)` *(wewn.)* | — |
| `_klasa(wynik)` *(wewn.)* | — |
| `_artykul(host, wyklucz_slug, pobierz, teraz)` *(wewn.)* | Wynik autora z jego ostatnich wpisow (bez wpisu, ktory wlasnie rozwazamy). |
| `_notka(nid, pobierz, teraz)` *(wewn.)* | — |
| `_klucz(cel, notki)` *(wewn.)* | Klucz cache: host publikacji (artykuly) albo numer notki; pusty, gdy cel nie ma ani jednego. |
| `_slug(url)` *(wewn.)* | — |
| `_wczytaj(plik)` *(wewn.)* | — |
| `_zapisz(plik, dane)` *(wewn.)* | Atomowo, zeby przerwany przebieg nie zostawil polowy pliku. |
| `_swieze(wpis, teraz, ttl)` *(wewn.)* | — |
| `ocen(cele)` | Nowe slowniki celow z `_odp_autora` = {"wynik": float|None, "n": int, "klasa": ...}. |
| `bez_kary(cel)` | Czy ten cel o niskiej odpowiadalnosci idzie bez kary (probka eksploracyjna) — po adresie, stale. |
| `wedlug_odpowiadalnosci(cele, **kw)` | Cele o niskiej odpowiadalnosci autora na koniec; reszta (i probka bez kary) w dotychczasowej kolejnosci. |
| `pola_dziennika(cel)` | Pola do dziennika komentarza; brak oceny = brak pol (stare wpisy i atrapy bez zmian). |

### `historia_konta.py` — co to konto już powiedziało na ten temat — z własnego dziennika do dwóch opublikowanych wpisów (notki bez typu MYSL i bez „I/my/me”, tytuły artykułów) o podobieństwie cosinusowym ważonym rzadkością słów, blok do promptu komentarza w ramieniu B (E23); prawdziwa ciągłość zamiast wymyślonych przeżyć

199 wierszy, 5 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_wektor(slowa, liczby, idf)` *(wewn.)* | — |
| `_cosinus(a, b)` *(wewn.)* | — |
| `powiazane(tekst)` | Wlasne opublikowane wpisy najbardziej zwiazane z `tekst`, od najstarszego. |
| `_skroc(tekst, ile)` *(wewn.)* | — |
| `blok(tekst)` | (blok do promptu albo "", liczba wpisow w bloku). |

### `pamiec_cien.py` — cień pamięci (etap N1, 1.11.2026) — dla każdego komentarza zapisuje do data/pamiec_cien.jsonl, co wstrzyknęłaby surowa pamięć własnej historii (historia_konta) przy progu produkcyjnym i dwóch luźniejszych, bez wpływu na tekst: rekord ze skrótem kluczowanym zapytania, pozycjami, tokenami, would_arm i statusem; fail-open, flaga PAMIEC_CIEN, limity czasu i rozmiaru

306 wierszy, 17 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_katalog(katalog)` *(wewn.)* | — |
| `gdzie_dziennika(klucz_celu)` | Postac celu, jaka dziennik zapisze jako `gdzie`: komentarz pod notka -> `note/c-<id>` (tak pisze `browser.wystaw_odpowiedz`), |
| `_kod()` *(wewn.)* | — |
| `_klucz(katalog)` *(wewn.)* | (klucz, id klucza). Tworzony raz, tryb 0600. Brak klucza = (None, None): rekord ma status `degraded`. |
| `_hmac(klucz, tekst)` *(wewn.)* | — |
| `_sha(tekst)` *(wewn.)* | — |
| `_uchwyt(autor)` *(wewn.)* | Znormalizowany uchwyt (jak w dzienniku: bez @, male litery); pusty, gdy go nie ma. |
| `profile()` | (nazwa, min. podobienstwo, min. rzadkich terminow, ile). „produkcja" zawsze z `HISTORIA_KONTA_*`: nie moze sie rozjechac |
| `digest_konfiguracji()` | — |
| `_tokeny_wpisu(tekst)` *(wewn.)* | — |
| `_tokeny_naglowka()` *(wewn.)* | Stala czesc bloku (naglowek i zasada uzycia z `historia_konta.blok`), liczona tylko gdy blok niepusty. |
| `_aktywne(teraz)` *(wewn.)* | Nazwy eksperymentow z `config.EKSPERYMENTY`, ktore trwaja w dniu decyzji (okno dat). Ramiona poza E23 zaleza od |
| `_pozycje(wpisy, teraz)` *(wewn.)* | — |
| `_agregaty(poz, n_kandydatow, ucieta_pula)` *(wewn.)* | — |
| `rekord(tekst_celu, klucz_celu)` | Zbuduj rekord cienia (bez zapisu). Szkielet powstaje PRZED wyszukiwaniem, wiec awaria wyszukiwania zostawia pelny |
| `_dopisz(plik, rec)` *(wewn.)* | — |
| `cien_komentarza(tekst_celu, klucz_celu, ramie_e23)` | Zapisz rekord cienia dla jednej proby komentarza i go zwroc; None, gdy wylaczone, pominiete albo nieudane. |

### `pamiec_proc.py` — haczyk opcjonalnej pamięci proceduralnej (6.12.2026) — przekazuje wywołania toru artykułu do prywatnego modułu w prywatne/ (ignorowanego przez git); bez modułu albo przy PAMIEC_PROC="off" nic nie robi; tryby off/on/ab, wyłącznik NIE_PAMIEC_PROC=off i plik data/PAMIEC_PROC_STOP; fail-open

147 wierszy, 11 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_log(tekst)` *(wewn.)* | — |
| `tryb()` | — |
| `_modul()` *(wewn.)* | — |
| `aktywny()` | — |
| `_ramie(run_id)` *(wewn.)* | — |
| `start(conn, run_id, brief, card, wznowiony_z)` | — |
| `krok(nazwa, obserwacja)` | — |
| `punkt(nazwa, dane)` | — |
| `blok_pisarza(card, glebokosc)` | Blok dopisywany na koncu promptu pisarza. Tryb "off": pusty napis (prompt bez zmian). |
| `koniec(status, **kw)` | — |
| `do_wznowienia()` | Przerwany artykul do kontynuacji (zweryfikowana karta, ewentualnie szkic), albo None. |

### `persona.py` — persona „Marit” (2.11.2026) — kanon zmyślonego życia i głos (persona/marit_v0.md), pas notek z życia (jedna na dobę, zasiewy z oknem dat, zapis dopowiedzeń z proweniencją), bramka na bio (publiczne API profilu, fail-closed), filtr wejścia (pomija pytania o naturę konta i prośby o kontakt) i tani filtr wyjścia na jawne „I am human / not a bot”; wyłączona flagą config.PERSONA

421 wierszy, 20 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `pomin_cel(tekst)` | Kategoria powodu pominiecia celu („natura” / „kontakt”) albo None. `do_nas=True`: tekst jest skierowany do konta (odpowiedz na nasz |
| `_natura_cache()` *(wewn.)* | — |
| `natura_klasyfikator(conn, run_id, tekst)` | „natura” (o nature konta), „natura_blad” (awaria = pomijamy) albo None. Wynik pamietany po skrocie tekstu. |
| `wyjscie_ok(tekst)` | (True, "") albo (False, nazwa wzorca): tekst NIE twierdzi wprost, ze autor jest czlowiekiem, ani nie zaprzecza botowi. |
| `_pobierz(url)` *(wewn.)* | — |
| `bio_ok()` | Czy PUBLICZNY profil zawiera zdanie ujawnienia. Wynik pamietany (TTL 1 h gdy tak, 5 min gdy nie); wszelki blad = False (fail-closed). |
| `aktywna()` | Persona jest wlaczona flaga ORAZ bramka na bio przechodzi. |
| `karta()` | — |
| `data_po_angielsku(dzien)` | — |
| `blok(nazwa_promptu)` | Blok persony do wstawienia po wspolnym glosie, albo "" (flaga wylaczona, prompt spoza listy, brak bramki na bio, brak karty). |
| `dziennik(zdarzenie, **pola)` | Dopisuje linie do data/persona_log.jsonl. Nigdy nie rzuca; limit rozmiaru. |
| `_jsonl(plik)` *(wewn.)* | — |
| `zasiewy_na_dzien(dzien)` | Zasiewy (ISO `dzien`) bez tych, ktorych okno nie obejmuje tego dnia. |
| `juz_dzis(dzien)` | Czy dziennik ma juz udana notke typu ZYCIE z tego dnia (UTC). |
| `wybierz_zasiew(dzien)` | Zasiew najdawniej niewykorzystany (wg `zycie_wystawiona` w dzienniku persony); przy remisie kolejnosc z pliku. |
| `zapis(ile)` | Ostatnie `ile` opublikowanych dopowiedzen (najstarsze pierwsze): data, tekst, nowe szczegoly. |
| `blok_zapisu(wpisy)` | Zapis do promptu: jedna linia na notke, z data. Pusto = „(nothing yet)”. |
| `sprawdz_spojnosc(conn, run_id, tekst, wpisy)` | Zgodnosc nowej notki z kanonem i zapisem (tani model). Sprzecznosc liczy sie tylko, gdy `note_says` stoi DOSLOWNIE |
| `notka_zycia(conn, run_id)` | Jedna notka z zycia na dobe (flagi `PERSONA` i `PERSONA_ZYCIE`, bramka na bio). Zwraca {"text", "zasiew", "model"} albo None. |
| `po_publikacji(z, wynik, run_id)` | Zapis po POTWIERDZONEJ publikacji: dziennik persony (do wyboru zasiewu) i dopowiedzenia (proweniencja dla badan pamieci). |

### `redaktor.py` — redaktor w cieniu (R1, 1.11.2026) — raz w tygodniu czyta raport co_dziala.json i zapisuje do data/redaktor_cien.jsonl dziennik decyzji redakcji: obserwacje, propozycje (temat, research, styl, dlugosc, pora) z dowodami z werdyktow, przewidywania i ich rozliczenie po terminie; notatka dla czlowieka w obserwatorium/redaktor.md; bez modelu, bez wplywu na tresc, flaga REDAKTOR_CIEN

474 wierszy, 24 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_wymiary(d)` *(wewn.)* | Wymiary raportu + FORMAT notki (zwykla / seria / rozkmina / mysl / promocja): `co_dziala` odklada go do osobnego pola `formaty`, |
| `_kat(katalog)` *(wewn.)* | — |
| `_jsonl(plik)` *(wewn.)* | — |
| `_tydzien(dzien)` *(wewn.)* | — |
| `_kod()` *(wewn.)* | Skrot commita. Bez `import stages` (to wciaga caly graf modulow bota do procesu obserwatorium): wprost z gita, z limitem czasu. |
| `wczytaj_raport(kat)` | `obserwatorium/co_dziala.json` albo None (brak lub uszkodzony). |
| `_klasa(g, jest_odniesieniem)` *(wewn.)* | lepiej / gorzej / brak_dowodu / za_malo / odniesienie — wg werdyktu policzonego przez `co_dziala` (nie liczymy od nowa). |
| `sygnaly(d)` | Plaska lista grup ze wszystkich wymiarow: {id, wymiar, grupa, klasa, n, klastrow, wzgl_tla, stosunek, przedzial_95, odniesienie, ostroznie...}. |
| `_liczniki(sygn)` *(wewn.)* | — |
| `_termin(dzis)` *(wewn.)* | — |
| `_dowod(s)` *(wewn.)* | — |
| `_przew_werdykt(s, dzis, okno_od)` *(wewn.)* | — |
| `_przew_nowe(s, dzis, okno_od)` *(wewn.)* | — |
| `_okno_dni(d, dzis)` *(wewn.)* | — |
| `propozycje(d, sygn, dzis, tydzien, otwarte)` | (propozycje, ile obcieto). Do MAKS_PROPOZYCJI; przy braku mocnych sygnalow pierwsza to „nie zmieniac polityki”. |
| `_obecna_grupa(d, wymiar, grupa)` *(wewn.)* | — |
| `_nowe_wzgl(n0, w0, n1, w1)` *(wewn.)* | Sredni (geometrycznie) wzgl. tla NOWYCH notek grupy: wzgl_tla(nowe) = exp((n1*ln w1 - n0*ln w0) / (n1 - n0)) — `co_dziala` liczy wzgl_tla jako |
| `_za_malo_nowych(p, g)` *(wewn.)* | Powod „bez rozstrzygniecia”, gdy od zapisu przybylo za malo notek lub niezaleznych jednostek (albo nie da sie tego policzyc); inaczej None. |
| `rozlicz_przewidywanie(p, d)` | (wynik, wartosc aktualna): potwierdzone / chybione / bez_rozstrzygniecia (za malo NOWYCH danych — to tez uczciwa odpowiedz). |
| `rozlicz(wpisy, d, dzis)` | Nowe linie „rozliczenie” dla propozycji, ktorych termin minal, a ktore nie byly jeszcze rozliczone. |
| `_otwarte(wpisy)` *(wewn.)* | (wymiar, grupa, typ przewidywania) z propozycji, ktorych jeszcze nie rozliczono (dla „polityki” wymiar i grupa sa puste). |
| `tekst(epoka, rozliczenia, ostatnie_rozliczenia)` | Notatka redaktora dla czlowieka (cien: nic z tego nie jest wykonywane). |
| `_dopisz(plik, rekordy)` *(wewn.)* | — |
| `zapisz()` | Jeden przebieg: rozlicz zapadle przewidywania, a jesli tego tygodnia nie ma jeszcze epoki, zapisz ja. Zwraca sciezke notatki |

### `promocja_repo.py` — promocja repo badawczego wlasciciela — raz w tygodniu (od czwartku 16:00 UTC) jedna notka z wynikiem z opublikowanych pakietow, nowosciami z repo i swieza praca z arXiv; liczby, „we" i brak badania zgodnosci stanu pilnuje kod

468 wierszy, 25 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_wzorce_zakazane()` *(wewn.)* | — |
| `wczytaj_stan()` | — |
| `zapisz_stan(stan)` | — |
| `tydzien(teraz)` | — |
| `nalezna(teraz, stan)` | Czy w tym przebiegu wolno pisac notke promujaca repo — i dlaczego nie. |
| `_get(url, **params)` *(wewn.)* | — |
| `commity_od(ostatni_sha, ile)` | Pierwsze linie commitow od `ostatni_sha` (bez merge'y, automatycznych aktualizacji i badania zgodnosci stanu). |
| `_liczba(s)` *(wewn.)* | — |
| `tabela_wynikow(readme)` | Wiersze tabeli „Every published lab program" z README (blok generowany kodem laboratorium). |
| `pakiet(sciezka, limit)` | Pytanie badawcze i zastrzezenia z README pakietu (tekst, bez badania zgodnosci stanu). |
| `prace_arxiv(teraz, ile)` | Swieze prace o pamieci agentow/LLM z ostatnich `DNI_ARXIV` dni (tytul, abstrakt, id). |
| `_pkt(x)` *(wewn.)* | — |
| `wybierz_wynik(tabela, stan)` | Ktory wynik niesie notke: najpierw program NOWY od ostatniej promocji, potem jeszcze nie promowany. |
| `karta(wynik, tabela, rodzaj, commity, tekst_pakietu)` | Fakty, z ktorych wolno pisac. Liczby w punktach procentowych sa tu policzone KODEM. |
| `_formy(x)` *(wewn.)* | Liczba i jej zaokraglenia (12.4 -> 12.4, 12; 0.250 -> 0.25, 0.250). |
| `liczby_spoza(notka, zrodla)` | Liczby z notki, ktorych nie ma (w zadnej formie) w zrodlach. Pojedyncze cyfry 0-9 i lata wolno. |
| `sprawdz_notke(tekst, zrodla)` | Co jest nie tak z notka (pusta lista = mozna wystawic). Zrodla = karta + praca z arXiv. |
| `oczysc(tekst)` | — |
| `napisz(karta_txt, prace)` | Jedno wywolanie modelu (+ jedna poprawka, gdy kod znajdzie bledy). Zwraca {tekst, praca, bledy, model}. |
| `z_linkiem(tekst)` | — |
| `metryki()` | — |
| `przygotuj(teraz, stan)` | Dane i karta na ten tydzien (bez modelu). None, gdy nie ma czego promowac. |
| `po_publikacji(stan, dane, notka, wynik_publikacji, teraz)` | Stan po POTWIERDZONEJ publikacji: tydzien zamkniety, co promowane, co widziane. |
| `blok(conn, run_id, wyslij)` | Wola go `run.py` w kazdym przebiegu dnia. Sam decyduje, czy dzis jest dzien promocji. |
| `main()` | — |

### `zaklady.py` — księga zakładów — publiczne zgadywania z notek serii liczone i rozliczane: wyciąg po publikacji, sprawdzenie wyszukiwarką (rozstrzygnięcie tylko z adresem z wyszukiwania), notka rozliczająca w kolejce serii, trafienia z przedziałem Wilsona i wynik Briera

689 wierszy, 32 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_teraz()` *(wewn.)* | — |
| `_dzis()` *(wewn.)* | — |
| `_przerywaja()` *(wewn.)* | Wyjatki, ktore przechodza przez kazdy etap (budzet, wylacznik) — jak `sledztwo._przerywaja`. |
| `zdarzenia()` | Wszystkie zdarzenia ksiegi, w kolejnosci zapisu. Brak pliku = pusta ksiega. |
| `dopisz(z)` | Dopisuje zdarzenie. False, gdy sie nie udalo — ksiega nigdy nie wywala przebiegu. |
| `stan_zakladow(lista)` | Zaklady zlozone ze zdarzen: {id: zaklad + wynik, sprawdzen, bledow, dowod, zrodla, w_kolejce, ...}. |
| `_notki_dziennika()` *(wewn.)* | — |
| `_klucz_grupy(w)` *(wewn.)* | Notki jednej serii maja wspolny poczatek `przeslanie_id` (czas-przebieg); MYSL — doba. |
| `grupy_do_wyciagu(teraz)` | Grupy opublikowanych notek, z ktorych jeszcze nie wyciagnelismy zakladow. |
| `_jedna_linia(x, dl)` *(wewn.)* | — |
| `_data(x)` *(wewn.)* | — |
| `_prawdopodobienstwo(x)` *(wewn.)* | — |
| `_slowa(tekst)` *(wewn.)* | Slowa tresci (>= 3 znaki, takze „xAI", „GPT"), bez szkieletu zdania, ktory narzuca prompt. |
| `_encje(tekst)` *(wewn.)* | Nazwy wlasne: slowa z wielkiej litery lub z cyfra wsrod liter (OpenAI, GPT-6, xAI), bez „We", miesiecy, dni tygodnia |
| `_podobne(a, b)` *(wewn.)* | Czy to ten sam zaklad: te same nazwy wlasne (jesli sa) I te same slowa tresci. „OpenAI wyda GPT-6 przed |
| `_cytat_w_notce(cytat, tekst)` *(wewn.)* | Czy cytat z modelu stoi w notce (>= `PROG_CYTATU` jego slow, co najmniej piec slow). |
| `oczysc_zaklady(dane, notki, dzis)` | Zaklady z odpowiedzi modelu po kontroli kodu: numer notki z listy, tresc, ZAKLAD WYNIKA Z NOTKI (cytat i nazwy |
| `_id_zakladu(zaklad, dzien)` *(wewn.)* | — |
| `wyciagnij(conn, run_id, grupa, dzis)` | Jedno wywolanie: zaklady z jednej grupy notek. Zapisuje zdarzenia `zaklad` i `wyciag` (nawet puste); |
| `_adres(u)` *(wewn.)* | Adres do porownania (bez kotwicy, bez koncowego ukosnika, male litery); pusty, gdy to nie jest adres http(s). |
| `zaklady_do_sprawdzenia(dzis)` | Otwarte zaklady po `check_from`, nie pytane przez `MIN_ODSTEP_SPRAWDZEN_DNI` (takze po bledzie); najblizszy |
| `sprawdz(conn, run_id, b, dzis)` | Jedno sprawdzenie zakladu wyszukiwarka. Zapisuje zdarzenie `sprawdzenie` ZAWSZE (takze przy bledzie), oddaje wynik. |
| `zaklady_do_rozliczenia(dzis)` | Rozstrzygniete zaklady bez notki rozliczajacej, najstarsze rozstrzygniecie pierwsze. Zaklad, przy ktorym |
| `_ostatnie_rozliczenie()` *(wewn.)* | — |
| `_tekst_rozliczenia_ok(tekst)` *(wewn.)* | Pusty napis, gdy tekst nadaje sie do publikacji; inaczej powod. Zapora wstrzykniec jak przy kazdej notce serii |
| `napisz_rozliczenie(conn, run_id, b)` | Tekst notki rozliczajacej z dowodu zakladu; pusty (i zdarzenie `rozliczenie_blad`), gdy model nic sensownego |
| `kolejkuj_rozliczenie(b, tekst, run_id)` | Wpis ROZLICZENIE do kolejki notek serii (gotowy tekst; fakty = dowod i adresy zakladu). |
| `obsluz(conn, run_id, na_serio)` | Wyciag -> sprawdzenia -> najwyzej jedno rozliczenie. Nigdy nie wywala przebiegu; czas z `_teraz()`. |
| `wilson(k, n, z)` | Przedzial Wilsona dla odsetka k z n (dobry takze przy malych n). |
| `statystyki(lista)` | Liczby ksiegi: stany, odsetek trafien z przedzialem (takze z wygaslymi jako chybionymi), Brier, kalibracja. |
| `tekst_statystyk(s)` | Sekcja raportu (linie markdown) — ta sama dla raportu tygodniowego i wywolania z linii polecen. |
| `main()` | — |

### `eksperymenty.py` — pomiar zmian — odbiór notek w grupach względem tła tygodnia, 95% przedział i werdykt (lepiej / gorzej / brak dowodu / za mało danych)

643 wierszy, 26 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_grupujacy(pole)` *(wewn.)* | Funkcja: wpis dziennika -> nazwa grupy. |
| `nasze_odpowiedzi_pod_notkami(dziennik)` | {numer notki: ile NASZYCH udanych odpowiedzi stoi pod nia} — z pola `gdzie` wpisu `odpowiedz`. |
| `wiersze(dziennik, pomiary, zapisy, od, do, rodzaj)` | Notki (albo restacki) z pomiarem po 72 h: wpis dziennika + liczby odbioru. |
| `_dzien(x)` *(wewn.)* | — |
| `odejmij_tlo(dane, okno, min_sasiadow)` | Kazdej notce: `lr` = log wyswietlen MINUS typowa notka konta z tego tygodnia. |
| `_rozne_okresy(a, b)` *(wewn.)* | Czy grupy pochodza z roznych okresow — wtedy trend miesza sie ze zmiana. |
| `_kwantyle(wartosci)` *(wewn.)* | — |
| `_bootstrap(a, b, stat)` *(wewn.)* | — |
| `_geo(r)` *(wewn.)* | — |
| `_na_100(r, pole)` *(wewn.)* | — |
| `_stosunek(a, b)` *(wewn.)* | Ile razy grupa `a` bije swoje tlo mocniej niz grupa `b` (patrz `odejmij_tlo`). |
| `_sd_log(r)` *(wewn.)* | — |
| `porownaj(dane, grupa, odniesienie)` | Grupy, ich miary i porownanie kazdej z grupa odniesienia. |
| `wiersze_komentarzy(dziennik, pomiary, od, do, rodzaje)` | Nasze komentarze (albo i odpowiedzi — `rodzaje`) z pomiarem i reakcjami. |
| `_odsetek(r)` *(wewn.)* | — |
| `porownaj_komentarze(dane, grupa, odniesienie)` | Grupy komentarzy: odsetek z reakcja, polubienia i odpowiedzi na 100. |
| `tygodnie(dni, nazwa, restacki)` | Tydzien po tygodniu eksperymentu z `plan` (`config.EKSPERYMENTY[nazwa]`). |
| `_slowa(tekst)` *(wewn.)* | — |
| `podobienstwo(a, b)` | Jaccard slow co najmniej czteroliterowych — 0 nic wspolnego, 1 te same slowa. |
| `_uchwyt(w)` *(wewn.)* | — |
| `raport_pamieci(dziennik, pomiary, od, do, cena_wejscia_usd_mln, wywolan_na_rozmowe)` | Liczby do monitoringu E21: pokrycie, ramiona, koszt, zachowanie, odbior. |
| `_drukuj_pamiec(od, do)` *(wewn.)* | — |
| `restacki_dziennika(dziennik, najnowsze, zapisy)` | Nasze restacki: doba, ostatnie wyswietlenia i zapisy przypisane (do tygodni E12). |
| `_wczytaj()` *(wewn.)* | — |
| `_drukuj_tygodnie(nazwa)` *(wewn.)* | — |
| `main(argv)` | — |

### `obserwatorium.py` — obserwatorium obu kont — dane dnia (wzrost, lejek, działania, koszt), dziennik zmian z reflogu i rejestru, tempo wzrostu i skutek zmian

1312 wierszy, 54 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `konta()` | Oba konta: katalog danych, repozytorium (dla reflogu), uchwyt i siostra. |
| `katalog()` | — |
| `_jsonl(p)` *(wewn.)* | — |
| `_dzien(ts)` *(wewn.)* | — |
| `stan_na_doby(wzrost)` | Stan konta na koniec doby UTC (ostatni pomiar dnia). |
| `nowi_na_doby(czytelnicy, siostra)` | Ilu NOWYCH ludzi pojawilo sie danego dnia na LISTACH profilu. |
| `_liczniki(s)` *(wewn.)* | — |
| `pozycje_tresci(statystyki, dziennik)` | Pomiary pogrupowane PO NUMERZE pozycji: {numer: {rodzaj, punkty, cudza, rodzaje}}. |
| `tresci_na_doby(statystyki, dziennik)` | Przyrosty licznikow tresci, przypisane do doby pomiaru. |
| `rekomendacje_na_doby(rekomendacje)` | Rekomendacje na koniec doby UTC (E20): ilu polecamy, ilu poleca NAS i ile |
| `pokrycie_pomiaru(statystyki)` | `pomiar_tresci: 1` dla kazdej doby od pierwszego do ostatniego NASZEGO pomiaru tresci. |
| `dzialania_na_doby(dziennik, siostra)` | Udane dzialania bota na dobe, plus ile z nich trafilo w siostre. |
| `koszt_na_doby(baza)` | Koszt na dobe w trzech czesciach, ktore razem daja caly rachunek z bazy. |
| `zrodla_zapisow(zrodla)` | Ostatni odczyt „skad przychodza czytelnicy i zapisy" (okno Substacka, 30 dni). |
| `_ile_zapisow(wezel)` *(wewn.)* | — |
| `_razem_panelu(w)` *(wewn.)* | Zapisy, ktore panel podaje jako RAZEM (`totals`) — obok rozbicia na zrodla. |
| `_suma_zrodel(w)` *(wewn.)* | — |
| `autorzy_notek(zrodla, podpis)` | {numer notki: "nasza" | "cudza"} z drzewa panelu zrodel. |
| `przypisane_tresciom(zrodla, dziennik, statystyki, podpis)` | Zapisy, ktore Substack przypisal konkretnym pozycjom (panel zrodel), wg rodzaju. |
| `_czas(s)` *(wewn.)* | — |
| `zgodnosc_panelu(zrodla)` | Czy panel sie sumuje: RAZEM (`totals`) == suma zrodel, w kazdym odczycie. |
| `brutto_netto(zrodla, wzrost)` | Zapisy brutto z panelu (okno 30 dni) wobec przyrostu licznika w TYM SAMYM oknie. |
| `pokrycie_list(czytelnicy, wzrost)` | Dlugosc list z profilu wobec licznika z najblizszej chwili (ostatni odczyt). |
| `pokrycie_komentarzy(dziennik, statystyki, dzis, dni)` | Ile naszych komentarzy i odpowiedzi z ostatnich `dni` pelnych dob ma choc jeden pomiar. |
| `jakosc_konta(k, dzis)` | Uzgodnienia jednego konta — zapisywane do `jakosc_<konto>.json`, czytane przez raport. |
| `podsumuj_konto(k)` | Wszystkie doby konta: stan, nowi, przyrosty tresci, dzialania, koszt. |
| `_zapisz_json(p, dane)` *(wewn.)* | — |
| `wczytaj_dni(konto)` | — |
| `zbierz()` | Podsumowania dni obu kont + nowe zmiany z reflogu i aktywacji. Idempotentne. |
| `zmiany()` | — |
| `dodaj_zmiane(wpis)` | Dopisuje zmiane, gdy jej `id` jeszcze nie ma. Zwraca, czy dopisal. |
| `zasiej()` | — |
| `importuj_reflog(k)` | Wdrozenia z git reflog repozytorium konta: kiedy HEAD przeszedl na nowy commit. |
| `importuj_aktywacje()` | Aktywacje presetow NIA (`aktywacje.jsonl`) — zmiany konfiguracji z odciskiem. |
| `_d(s)` *(wewn.)* | — |
| `netto(dni, pole)` | Zmiana stanu (np. subskrybentow) doba do doby — tylko miedzy sasiednimi dobami. |
| `okno(dni, do, ile)` | — |
| `tempo(dni, do, ile)` | Wzrost i lejek w oknie `ile` dob konczacym sie `do` (wlacznie). |
| `_srednia_dobowa(dni, daty, pole)` *(wewn.)* | (srednia dobowa, ile dob z danymi). Liczniki tresci — tylko doby z `pomiar_tresci`. |
| `skutek(dni, dni_kontrola, kiedy, ile, dzis)` | Przed/po zmianie (srednie dobowe) i roznica roznic wzgledem drugiego konta. |
| `_poziom(dni, pole, dzien)` *(wewn.)* | — |
| `przyrost_miedzy(dni, od, do)` | Zmiana licznikow miedzy stanem na koniec doby `od` a stanem na koniec doby `do`. |
| `pierwszy_odczyt(dni)` | Doba pierwszego odczytu OBU licznikow — dzien 0 porownania wedlug wieku. |
| `tygodnie_netto(dni, wczoraj, ile)` | Ostatnie `ile` PELNYCH tygodni (pon-niedz, koniec najpozniej wczoraj): (od, do, przyrost). |
| `wedlug_wieku(dni, kroki)` | Skumulowany przyrost od pierwszego odczytu, po `n` dobach (None = brak odczytu w tej dobie). |
| `kroczace_7(dni, wczoraj, ile)` | Dla kazdej z ostatnich `ile` dob: przyrost netto w 7 dobach konczacych sie ta doba. |
| `wskazniki_zasiegu(dni, wczoraj)` | Ostatnie 7 dob wobec 7 poprzednich: suma i liczba dob z pomiarem, osobno dla kazdego wskaznika. |
| `_razy(a, b)` *(wewn.)* | Iloraz `a / b` jako „2.5x"; „—" przy braku danych albo zerowym mianowniku. |
| `sekcja_tempo(dane, wczoraj)` | Blok raportu „Tempo przyrostu”: ten sam rachunek dla kazdego konta, obok siebie. |
| `_f(v, znak)` *(wewn.)* | — |
| `_zrodla(konto)` *(wewn.)* | — |
| `_jakosc(konto)` *(wewn.)* | — |
| `raport(dni_raportu, dzis)` | — |
| `main(argv)` | — |

### `laboratorium.py` — laboratorium — tygodniowy raport badawczy obu kont: prędkość przyrostu z przedziałami, dawka → skutek, notki tygodniami, atrybucja zapisów

470 wierszy, 18 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_t95(df)` *(wewn.)* | — |
| `przedzial_poissona(k, okres)` | 95% dla tempa zliczen `k` w `okres` (przyblizenie Byara). None dla k < 0. |
| `iloraz_tempa(a, b)` | Iloraz dwoch zliczen w rownych oknach z 95% (log-normalny). None przy zerze. |
| `nachylenie(y)` | Regresja liniowa y na numer tygodnia: nachylenie (osob/tydzien na tydzien) z 95%. |
| `_rangi(v)` *(wewn.)* | Rangi z remisami usrednionymi (1 = najmniejszy). |
| `_pearson(a, b)` *(wewn.)* | — |
| `spearman(x, y, permutacji, ziarno)` | Rho Spearmana i p dwustronne z permutacji (stale ziarno — powtarzalne). |
| `reszty(y, x)` | Reszty z regresji y na x — przyrost PO odjeciu tego, co tlumaczy zasieg. |
| `zapisy_z_listy(dane)` | Zapisy BRUTTO na dobe z najnowszej kopii listy subskrybentow i data tej kopii. |
| `tygodnie(dni, wczoraj, ile, zapisy, data_kopii)` | Pelne tygodnie (pon-niedz) z przyrostem netto i sumami dzialan oraz zasiegu. |
| `notki_tygodniami(dane, dzis, ile)` | Mediana wyswietlen i dlugosci notek wedlug tygodnia publikacji (notki >= 3 dni). |
| `katy_serii(dane, dzis)` | Co sie klika w seriach sledczych: mediana wyswietlen notek wedlug rodzaju kata |
| `policz_konto(dni, dane, zrodla, wczoraj, dzis)` | — |
| `policz(wczoraj)` | — |
| `_liczba(x)` *(wewn.)* | Mediana bez „.0" przy liczbie calkowitej; brak = „—". |
| `_rho(z)` *(wewn.)* | — |
| `tekst(w)` | — |
| `zapisz()` | — |

### `co_dziala.py` — co działa — statystyki NIE jako produktu: formaty notek, wymiary (kąt, długość, pora, model...), eksperymenty także po seriach, koszt tematu i notki, sprawdzenie faktów, potok, wzrost, zakłady i czujnik; werdykt tylko z przedziałem 95%, grupa poniżej progu to „za mało danych”

863 wierszy, 39 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_jsonl(plik)` *(wewn.)* | — |
| `_json(plik, domyslnie)` *(wewn.)* | — |
| `zbierz_dane()` | Wszystko, czego raport potrzebuje, z plikow NIE (`config.DATA_DIR`). Tylko odczyt. |
| `_wczytaj_dni()` *(wewn.)* | Doby konta NIE policzone przez obserwatorium (`zbierz`); brak pliku = pusto. |
| `koszty_z_bazy(baza)` | Koszt wywolan z `calls` (produkcja): {'run': {run_id: usd}, 'purpose': [(doba, purpose, usd)]}. Pusto, gdy brak bazy. |
| `_run_z_przeslania(e)` *(wewn.)* | Numer przebiegu sledztwa z `przeslanie_id`: „202610251853-499-3-power_shift" (od 25.10.2026) albo starszy |
| `format_notki(e, rozkminy)` | Format notki z wpisu dziennika. `przeslanie_id` wygrywa z `typ`: MYSL i promocje nie maja przeslania. |
| `_slow(e)` *(wewn.)* | — |
| `_kubelek(x, kubelki)` *(wewn.)* | — |
| `_kiedy(e)` *(wewn.)* | — |
| `grupowania(rozkminy, kategorie)` | Wymiary tabel: {klucz: (tytul, funkcja wpis -> grupa, filtr wpisow)}. Filtr zaweza do notek, o ktorych wymiar mowi. |
| `wiersze_epoki(dane, od, do)` | Notki z pomiarem po 72 h od `od` z tlem policzonym na WSZYSTKICH notkach od `TLO_OD`. |
| `zero_wyswietlen(dane, od)` | Notki epoki z dojrzalym pomiarem i zerem wyswietlen (poza porownaniem `eksperymenty.wiersze`). |
| `_mediana(v)` *(wewn.)* | — |
| `_klaster(x)` *(wewn.)* | Niezalezna jednostka notki: seria (cztery notki jednej historii nie sa niezalezne), a poza seria — doba publikacji |
| `_po_klastrach(rows)` *(wewn.)* | Lista klastrow, kazdy jako lista `lr` jego notek. |
| `_sr(klastry)` *(wewn.)* | — |
| `ci_klastrow(a, b)` | (stosunek, dolny, gorny) grupy `a` do `b`: bootstrap 95% po KLASTRACH (losujemy cale serie/doby z powtorzeniami, |
| `_wykrywalny(a, b, wszystkie)` *(wewn.)* | Najmniejszy wykrywalny efekt (moc 80%, 5%) przy tej liczbie niezaleznych jednostek. |
| `tabela(rows, grupa, odniesienie)` | `eksperymenty.porownaj` (opis grup, wybor odniesienia) + kolumny, ktorych tam nie ma, + WERDYKT z bootstrapu po |
| `porownanie_po_seriach(rows, nazwa)` | Eksperyment, w ktorym ramie dostaje CALA SERIA (E22): notki jednej serii nie sa niezalezne, wiec bootstrap |
| `grupa_kosztu(purpose)` | — |
| `koszt_wg_grup(koszty, od, do)` | — |
| `koszt_serii(dane, rows, rozkminy, od, teraz)` | Koszt tematu sledztwa i notki wedlug formatu (seria / rozkmina) oraz koszt na 1000 wyswietlen po 72 h. |
| `sprawdzenie_faktow(dane, rozkminy, od)` | Pole `fc` (od 27.10.2026): ile notek mialo obalone twierdzenie, ile naprawiono, ile zastrzezen, ile bez sprawdzenia. |
| `potok(dane, rozkminy, od, teraz)` | Ile sledztw, ile notek z nich powstalo, wyszlo i wygaslo w kolejce; ile dni od sledztwa do pierwszej notki. |
| `czujnik(dane, teraz)` | — |
| `artykuly(dane, ile)` | Ostatnie artykuly (najnowszy pomiar kazdego): wyswietlenia, otwarcia maila, reakcje, subskrypcje w oknie doby. |
| `ruch_wychodzacy(dane, rows, od)` | Restacki wedlug zasiegu po 72 h wobec notek tej samej epoki (mediana) oraz liczby dzialan wychodzacych w oknie 7 dob |
| `wzrost(dane, dzis)` | Tempo i lejek konta z obserwatorium (`dni_NIE.json`); brak pliku = puste. |
| `policz(dane, od, dzis)` | — |
| `od_dzis(s)` | — |
| `_zaklady()` *(wewn.)* | — |
| `wnioski(w)` | Wnioski z liczb, bez zgadywania: co jest dowiedzione, czego brakuje i ile notek potrzeba. |
| `_p(x, jednostka)` *(wewn.)* | — |
| `_wiersz_tabeli(nazwa, g, odn)` *(wewn.)* | — |
| `tekst(w)` | — |
| `zapisz(od)` | `obserwatorium/co_dziala.md` i `.json` + jedna linia na dobe w `co_dziala.jsonl` (historia do trendow). |
| `main(argv)` | — |

### `aktualne_modele.py` — jakie modele istnieją DZIŚ; pytane na żywo, nie z pamięci

186 wierszy, 4 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_swieze(dane)` *(wewn.)* | Czy zapisana odpowiedz jest jeszcze wazna. |
| `wczytaj()` | Ostatnia zapisana odpowiedz. Pusty slownik, gdy nie ma albo jest zepsuta. |
| `pobierz(conn, run_id, wymus)` | Aktualny stan modeli. Z pliku, gdy swiezy; inaczej pyta na nowo. |
| `jako_tekst(dane)` | Stan modeli w postaci, ktora wchodzi do promptu. |

### `nowe_modele.py` — nowe modele wchodzą same: w tej samej rodzinie i dopiero po próbie

515 wierszy, 17 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `najlepszy_w_rodzinie(dostawca, rodzina, lista)` | Najlepszy kandydat rodziny z listy dostawcy `{identyfikator: data_wydania}`. |
| `zdecyduj(obecne, listy)` | Zamiany do sprawdzenia proba. Nic tu nie wola sieci. |
| `odpowiedz_jest_ok(tekst)` | Czy odpowiedz proby to obiekt JSON z `ok: true`. |
| `zastosuj_w_procesie(rola, stary, nowy)` | Zamiana dziala od razu, bez czekania na nastepny start procesu. |
| `_naglowki_anthropic()` *(wewn.)* | — |
| `_naglowki_deepseek()` *(wewn.)* | — |
| `lista_modeli()` | Spis modeli u dostawcow. `None` przy bledzie albo pustej liscie. |
| `proba_obrazu(model, conn, run_id)` | Generate one real image with production size/quality before switching. |
| `proba_odpowiedzi(dostawca, model)` | Czy model odpowiada poprawnym JSON-em. (ok, opis, tokeny_wej, tokeny_wyj). |
| `proba_wyszukiwania(model)` | Czy model DeepSeeka NAPRAWDE wyszukuje — TA SAMA droga co produkcja. |
| `wczytaj()` | — |
| `zapisz(stan)` | — |
| `_mlodsze_niz(kiedy, godzin)` *(wewn.)* | — |
| `_do_dziennika(rodzaj, **pola)` *(wewn.)* | Wpis do dziennika dzialan. Nigdy nie przerywa przebiegu. |
| `_wolno_placic(conn, run_id, model)` *(wewn.)* | Pusty napis, gdy budzet i wylacznik pozwalaja na probe; inaczej powod. |
| `_zapisz_koszt(conn, run_id, dostawca, model, tin, tout, szukan, ok, opis)` *(wewn.)* | — |
| `sprawdz(conn, run_id, wymus)` | Raz na dobe: lista, decyzje, proby, zapis. Nigdy nie wywala przebiegu. |

### `model_registry.py` — rodzina modelu dla każdej roli i porównywanie wersji — wspólne dla `nowe_modele` i wczytania wyboru

36 wierszy, 2 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `version(model)` | — |
| `in_family(model, provider, family)` | — |

### `research.py` — dogrywka researchu: księga pytań śledztwa (status każdego pytania z cytatem), pościg za dokumentem pierwotnym, konkurencyjne wyjaśnienia artykułu z puli, twardy sufit kosztu

1533 wierszy, 52 funkcji na poziomie modułu, 1 klas

| funkcja | co robi |
|---|---|
| `_json(value)` *(wewn.)* | — |
| `_hash(value)` *(wewn.)* | — |
| `_text(value, limit)` *(wewn.)* | — |
| `_list(value)` *(wewn.)* | — |
| `url_key(url)` | Keep meaningful query arguments and different documents on one host. |
| `_write(path, value)` *(wewn.)* | — |
| `_spent(conn, run_id)` *(wewn.)* | — |
| `_parse(raw)` *(wewn.)* | — |
| `_call(conn, run_id, purpose, prompt, stop_usd, **kwargs)` *(wewn.)* | — |
| `_prompt(name, **fields)` *(wewn.)* | — |
| `_view(evidence)` *(wewn.)* | Whole passages only, with a bounded aggregate input. |
| `_refs(items, sources)` *(wewn.)* | — |
| `_assessment(raw, view)` *(wewn.)* | No invented URLs/quotes; unsupported answers stay unresolved. |
| `_assess(conn, run_id, question, evidence, attempted, stop_usd)` *(wewn.)* | — |
| `_search(conn, run_id, question, gap, seen, dowod, gdzie, stop_usd, odrzuc)` *(wewn.)* | `dowod` i `gdzie` z planu redaktora (25.10.2026): czego szukamy i gdzie taki |
| `_liczba(tekst)` *(wewn.)* | „8,675" i „8675" to ta sama liczba w pytaniu i w dokumencie. |
| `_terminy(tekst)` *(wewn.)* | — |
| `_podziel(tekst)` *(wewn.)* | Kawalki ok. `ROZMIAR_KAWALKA` znakow, ciete na akapitach, a dlugi akapit |
| `uloz_kawalki(tekst, slowa, limit)` | Tekst dokumentu przyciety do `limit` znakow, ale z kawalkow najblizszych pytaniu. |
| `_extract(conn, run_id, question, gap, corpus, slowa, stop_usd)` *(wewn.)* | Doslowne fragmenty z nowych dokumentow. `slowa` (tryb ksiegi) wlacza ukladanie |
| `deepen(conn, run_id, question, evidence, corpus, max_rund, pytania, stop_usd)` | Return enriched evidence and an auditable dossier. At most `max_rund` searches |
| `_host_na_liscie(host, lista)` *(wewn.)* | — |
| `_zrodlo_zakazane(url)` *(wewn.)* | — |
| `_w_wynikach(key, real)` *(wewn.)* | Czy adres od modelu jest jednym z adresow, ktore oddala wyszukiwarka (17.11.2026). |
| `_warianty(key)` *(wewn.)* | Ten sam dokument pod „www." i bez, przez http i https. 25.10.2026: w probie o Kimi |
| `_norm_zapytania(zapytanie)` *(wewn.)* | Zapytanie do porownania: male litery, bez cudzyslowow i interpunkcji. |
| `_norm_fragmentu(tekst)` *(wewn.)* | — |
| `_int(value)` *(wewn.)* | — |
| `_data_zdarzenia(value)` *(wewn.)* | YYYY-MM-DD, YYYY-MM albo YYYY — inaczej None. |
| `_wpis_ksiegi(p, ident)` *(wewn.)* | Pytanie planu (albo wpis wczesniejszej ksiegi) w ksztalcie wpisu ksiegi. |
| `_wpisy_z_pytan(question, pytania)` *(wewn.)* | Ksiega z pytan planu: stale id, waga 1-3, plus Q0 — glowne pytanie briefu. |
| `_widok_ksiegi(grupy, limit)` *(wewn.)* | Widok dla modelu: zrodla w kolejnosci `grupy` [(zrodlo, [fragmenty])], kazdy |
| `_teksty_dowodow(evidence)` *(wewn.)* | — |
| `_sprawdz_zasiane(wpisy, evidence)` *(wewn.)* | Wpis z poprzedniej ksiegi zachowuje odpowiedz tylko wtedy, gdy jej fragment stoi |
| `_cytaty_ksiegi(cites, widok_po_id, teksty)` *(wewn.)* | Cytat ksiegi = fragment wskazany para {source_id, excerpt_index}. Kod sprawdza, ze |
| `_wywolaj_ksiege(conn, run_id, question, paczka, widok, stop_usd, dzis)` *(wewn.)* | Jedna paczka statusow, z pamiecia podrecza jak `_assess` (ten sam prompt w ciagu |
| `_pozycje_ksiegi(raw)` *(wewn.)* | Lista pozycji odpowiedzi ksiegi. Proba 25.10.2026: czesc paczek wracala bez zadnego |
| `_id_pozycji(item, po_id)` *(wewn.)* | Id pozycji odpowiedzi w paczce: „Q3", „q3", 3, „Q3:" albo dokladny tekst pytania. |
| `_scal_statusy(paczka, raw, widok, teksty, dzis)` *(wewn.)* | Wynik paczki do ksiegi. Zasady kodu, nie prosby w prompcie: |
| `_ocen_ksiege(conn, run_id, question, wpisy, widok, evidence, stop_usd, dzis)` *(wewn.)* | Jedno przejscie statusow w paczkach po `PACZKA_KSIEGI`. Ucieta odpowiedz albo zly |
| `_nastepne_pytanie(wpisy)` *(wewn.)* | Ktore pytanie dostaje runde i jakim zapytaniem — albo None. |
| `_instytucja(cytat)` *(wewn.)* | — |
| `_dodaj_oryginaly(wpisy, evidence)` *(wewn.)* | — |
| `_runda_ksiegi(conn, run_id, question, wpis, zapytanie, seen, znane, evidence, stop_usd, rekord)` *(wewn.)* | Szukanie, pobranie i wyciag dla jednego pytania. Oddaje NOWE dowody albo []. |
| `_nakladka(wpisy)` *(wewn.)* | Ksiega w starym ksztalcie `assessment` — dla `attach`, `synthesis_question` |
| `_drukuj_ksiege(wpisy)` *(wewn.)* | — |
| `_deepen_ksiega(conn, run_id, question, evidence, corpus, max_rund, pytania, stop_usd)` *(wewn.)* | Badanie sledztwa wedlug ksiegi pytan (opis przy `deepen`). |
| `stan_ksiegi(dossier)` | {"pytan","odpowiedziane","czesciowe","otwarte","nie_teraz","pokrycie_waga12"} — |
| `_ksiega_tekstem(dossier)` *(wewn.)* | Ksiega dla syntezy: status, odpowiedz i hosty zrodel, otwarte nazwane wprost. |
| `synthesis_question(question, dossier)` | — |
| `attach(card, dossier)` | — |
| `dokument(conn, run_id, co, kto, gdzie, seen)` | Celowane szukanie JEDNEGO dokumentu pierwotnego (spec §6 „Primary documents"). |

### `karta_wynikow.py` — te same liczby dla poligonu i produkcji co tydzień — jeden przyrząd, jedne definicje, tylko odczyt

530 wierszy, 23 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `konta()` | Konta wlasciciela: nazwa, katalog danych, uchwyt na Substacku. |
| `_czas(s)` *(wewn.)* | — |
| `_jsonl(sciezka)` *(wewn.)* | — |
| `_w_oknie(kiedy, od, do)` *(wewn.)* | Czy znacznik czasu wypada w dobach [od, do] wlacznie (UTC). |
| `wzrost(wpisy, od, do)` | Stan konta na koniec okna i zmiana wobec konca doby przed oknem. |
| `dzialania(dziennik, od, do)` | Ile czego wyszlo naprawde (`udane`), bez zdarzen `skutek`. |
| `_reagujacy(dziennik, wlasne)` *(wewn.)* | Numer naszej tresci -> uchwyty spoza wlasnych kont, ktore na nia zareagowaly. |
| `odzew_komentarzy(dziennik, od, do, wlasne)` | Odsetek komentarzy z reakcja, na komentarzach starszych niz 48 h. |
| `nowi_reagujacy(dziennik, od, do, wlasne)` | Ile uchwytow zareagowalo na nas PIERWSZY RAZ w historii konta w tym oknie. |
| `zasieg_72h(statystyki, dziennik, od, do)` | Mediana wyswietlen po 72 h dla notek i restackow opublikowanych w oknie |
| `odbior_po_stykach(statystyki, dziennik, zrodla, od, do)` | Notki spoza branzy wobec branzowych — miara decyzji E6 (silnik tematow). |
| `_odbior_grup(statystyki, dziennik, zrodla, od, do, grupa)` *(wewn.)* | Ta sama selekcja i miara co `odbior_po_stykach`, dowolny podzial notek. |
| `_grupa_radaru(e)` *(wewn.)* | — |
| `_grupa_glebi(e)` *(wewn.)* | — |
| `_grupa_koncowki(e)` *(wewn.)* | — |
| `_grupa_wniosku(e)` *(wewn.)* | — |
| `odbior_radar_glebia(statystyki, dziennik, zrodla, od, do)` | — |
| `zrodla_z_problemem(dane, dni_bez_wpisow, porazek)` | Zrodla, ktore nie odpowiadaja albo od dawna nic nie maja (27.09.2026) — |
| `zapisy(zrodla, dziennik)` | Zapisy z ostatniego odczytu Substacka (okno 30 dni) i przypisania do |
| `koszt(baza, od, do)` | Koszt przebiegow produkcyjnych w oknie: razem, na dobe i trzy etapy. |
| `karta(nazwa, dane, od, do, wlasne)` | — |
| `_wiersze(k)` *(wewn.)* | — |
| `main(argv, lista_kont)` | — |

### `cennik_dostawcy.py` — stawka nowego modelu z oficjalnego cennika dostawcy, sprawdzana przy zamianie; bez niej 1:1 jak poprzednik

186 wierszy, 9 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `dostawca_modelu(model)` | Dostawca, ktorego cennik umiemy odczytac; None dla reszty. |
| `_kwota(tekst)` *(wewn.)* | — |
| `nazwa_anthropic(model)` | `claude-opus-5-5` -> „Claude Opus 5.5"; data na koncu nie zmienia nazwy. |
| `z_cennika_anthropic(md, model)` | Stawka z tabeli cen modeli w dokumentacji Anthropic; None, gdy nie ma. |
| `z_cennika_openai(strona, model)` | Stawka z pierwszego wiersza modelu na stronie cennika OpenAI. |
| `wiarygodna(cena, wzor)` | Czy liczby wygladaja na cennik: wejscie < wyjscie, cache <= wejscie, |
| `podwyzka(cena, wzor)` | O ile nastepca drozszy od poprzednika (0.25 = o 25%), po wejsciu + wyjsciu. |
| `_pobierz(url)` *(wewn.)* | — |
| `stawka_u_dostawcy(model, wzor, pobierz)` | (stawka, zrodlo) z cennika dostawcy albo (None, powod). Bez wyjatkow. |

### `artykul_z_puli.py` — artykuł bierze temat z tej samej puli, co notki

3771 wierszy, 73 funkcji na poziomie modułu, 1 klas

| funkcja | co robi |
|---|---|
| `temat_z_faktu(conn, run_id, fakt, ponow)` | Zamienia udokumentowany fakt w brief artykulu. |
| `glebokosc_z_oceny(ocena)` | RICH / SINGLE / THIN — liczone z tego, co `warto_pisac` ZOBACZYLO. |
| `uniesie_artykul(brief)` | Allow documented breadth, a later development or distinct explanatory questions. |
| `wybierz_fakt(conn, run_id, ile)` | Swiezy fakt z puli ciekawostek, ktory NIE powtarza zadnego artykulu. |
| `main()` | Otwiera przebieg, oddaje robote i ZAMYKA go — takze przy wyjatku. |
| `_zrob_miejsce_na_fakt(card)` *(wewn.)* | Robi miejsce na wstrzykniete twierdzenie, nie tracac zadnego ZRODLA. |
| `_rozszerz_najstarsze(card, data_faktu)` *(wewn.)* | Data wstrzyknietego zrodla wazy — ale TYLKO w strone ostrzezenia. |
| `_przebieg(conn, run_id)` *(wewn.)* | — |
| `_teraz()` *(wewn.)* | Zegar przebiegu — osobna funkcja, zeby test mogl przestawic czas |
| `_arg(nazwa)` *(wewn.)* | Wartosc flagi `nazwa <wartosc>`; None, gdy flagi nie ma, pusty napis, |
| `_wydano(conn, run_id)` *(wewn.)* | Ile przebieg wydal do tej pory (tabela `calls`). Awaria = 0: to licznik |
| `_klucz_url(url)` *(wewn.)* | Ten sam klucz adresu, ktorym `sledztwo.ocena_historii` porownuje zrodla |
| `_host_url(url)` *(wewn.)* | — |
| `_twierdzenia(card)` *(wewn.)* | — |
| `_norm(tekst)` *(wewn.)* | — |
| `_plik_stanu(rid)` *(wewn.)* | — |
| `_zapisz_stan(stan)` *(wewn.)* | Stan na dysk po kazdym etapie — atomowo i bez wyjatku. |
| `_wczytaj_stan(rid)` *(wewn.)* | — |
| `_tekst_z_kanalu(zrodlo)` *(wewn.)* | Tekst wpisu z zapasu feedu (`korpus_kanalow`), gdy strony nie dalo sie pobrac. |
| `_pobierz_zrodla_historii(conn, run_id, zrodla)` *(wewn.)* | (pobrane dokumenty, raport pobran) — zrodla historii PRZED planem. |
| `_ledes(corpus, ile)` *(wewn.)* | Poczatki najdluzszych pobranych zrodel historii — material planu. |
| `_brief_sledztwa(conn, run_id, wybrana, sledztwo)` *(wewn.)* | Pytanie glowne sledztwa (spec §2 etap 5) z jedna ponowka ogolnika. |
| `_plan_zapasowy(wybrana, powod)` *(wewn.)* | Plan ze stalych pytan, gdy modul planu nie oddal niczego uzywalnego. |
| `_plan(conn, run_id, wybrana, pytanie, ledes, typ)` *(wewn.)* | Plan redaktora (`sledztwo_plan.plan_sledztwa`) z zewnetrznym zapasem. |
| `_pytania_tekstem(pytania)` *(wewn.)* | Lista pytan do klasyfikacji i syntezy — z modulu planu, a gdy ten nie |
| `_plan_do_kart(plan)` *(wewn.)* | — |
| `_pelny_tekst_url(url)` *(wewn.)* | Strona streszczenia arXiv niesie ok. tysiaca znakow; pelny tekst pracy to PDF, a `stages.fetch` |
| `_poscig_dokumentow(conn, run_id, plan, corpus)` *(wewn.)* | (pobrane dokumenty pierwotne, raport: nazwane wobec zdobytych) — spec §6. |
| `_nazwany_model(wybrana)` *(wewn.)* | Czy klucze historii wygladaja na nazwe modelu (litery i cyfry: „X-5", „K3.1") |
| `_glosy_i_cennik(sledztwo, wybrana, typ)` *(wewn.)* | Glosy ludzi z Hacker News i cennik OpenRouter (darmowe, bez klucza). |
| `_dossier_do_stanu(dossier)` *(wewn.)* | Dossier bez dowodow i starych ocen — dowody leza w stanie osobno. |
| `_scal_dossier(pierwsze, drugie)` *(wewn.)* | Ksiega planu + ksiega krytyka w jednym dossier. |
| `_stan_ksiegi(dossier)` *(wewn.)* | — |
| `_ranking_do_rekordu(ranking, historie, ile)` *(wewn.)* | Czolowka rankingu do rekordu sledztwa — material MYSL na inny temat |
| `_rekord_sledztwa(stan)` *(wewn.)* | Rekord do `sledztwa.jsonl` — pamiec dla bramki, limitow, planu (6 ostatnich |
| `_zapisz_rekord(stan, sledztwo, na_serio)` *(wewn.)* | — |
| `_do_kolejki(sledztwo, przes, wybrana, card, rid, poziom)` *(wewn.)* | Katy do kolejki notek; zly kat odpada z logiem, reszta wchodzi. |
| `_poziom(sledztwo, wybrana, card, dossier)` *(wewn.)* | Poziom tematu (`sledztwo.poziom_tematu`, spec §5) z zapasem S. |
| `_katy_serii(conn, run_id, stan, zegar, sledztwo, na_serio)` *(wewn.)* | Etapy 15-17: poziom -> katy -> REKORD -> kolejka. Wspolne dla swiezego |
| `_badanie_sledztwa(conn, run_id, stan, zegar, sledztwo, na_serio)` *(wewn.)* | Etapy 5-14 po wyborze historii, potem `_katy_serii`. |
| `_dokumenty_lekko(conn, run_id, wybrana, brief, corpus)` *(wewn.)* | Lekki tor: nazwij najwyzej dwa dokumenty pierwotne (jedno tanie wywolanie) i znajdz je tym samym |
| `_badanie(conn, run_id, stan, zegar, sledztwo, na_serio)` *(wewn.)* | Wybor toru badania: lekki (domyslny) albo gleboki (`--gleboko` / `config.SLEDZTWO_TRYB`). |
| `_badanie_lekkie(conn, run_id, stan, zegar, sledztwo, na_serio)` *(wewn.)* | — |
| `_seria_lekka_etap(conn, run_id, stan, zegar, sledztwo, na_serio)` *(wewn.)* | Seria jednym wywolaniem -> REKORD PRZED KOLEJKA -> kolejka (jak `_katy_serii`, bez poziomow). |
| `_po_awarii(stan, sledztwo, na_serio, exc)` *(wewn.)* | Wyjatek w srodku sledztwa: stan, raport i — po oplaconym planie — rekord. |
| `_nowy_stan(conn, run_id, na_serio)` *(wewn.)* | — |
| `_zaklady_przy_okazji(conn, run_id)` *(wewn.)* | Ksiega zakladow (`zaklady.obsluz`) przy zegarowym przebiegu sledztwa: wyciag z notek, ktore wyszly, |
| `_przebieg_sledztwa(conn, run_id)` *(wewn.)* | Sledztwo: wybor historii -> brief -> zrodla historii (PRZED planem) -> plan |
| `_przebieg_rozkminy(conn, run_id)` *(wewn.)* | ROZKMINA (26.10.2026): okno katalizatorow z roznych historii -> lekki tor -> seria przekrojowa -> kolejka. |
| `_wznow_sledztwo(conn, run_id, rid_tekst)` *(wewn.)* | `--z-sledztwa <run_id>`: zapisany stan -> etapy 15-17 (poziom, katy, rekord, |
| `_kat_analizy(sledztwo, rodzaj)` *(wewn.)* | — |
| `_rekordy_pierwotne(card)` *(wewn.)* | Ile roznych zrodel PRIMARY albo INDEPENDENT stoi za potwierdzonymi |
| `_wpis_ksiegi_kata(q, ksiega)` *(wewn.)* | Wpis ksiegi, na ktorym stoi kat. Model oddaje `q` jako id („Q3"), liste id, |
| `_werdykt_z_dowodami(stan)` *(wewn.)* | Kat-werdykt, ktorego dowody za i przeciw stoja w ksiedze (spec §5). |
| `_ocena_kandydata(stan, teraz, w_tescie, uzyte)` *(wewn.)* | (nadaje sie, czego brakuje, miary) — regula artykulu ze sledztwa (spec §5), |
| `_uzyte_twierdzenia(sledztwo, stan)` *(wewn.)* | Twierdzenia, na ktorych staly WYDANE notki serii tej historii. None, gdy |
| `_kandydat_ze_sledztwa(w_tescie)` *(wewn.)* | Najlepszy zapisany stan sledztwa na artykul tygodnia albo None. |
| `_braki_stanu_lekkiego(stan, teraz)` *(wewn.)* | Czego brakuje lekkiemu stanowi, zeby w ogole dostac teze: produkcja, wiek, brak artykulu z tego stanu, katy i karta. |
| `_kandydat_lekki(conn, run_id, teraz)` *(wewn.)* | Najlepszy stan lekkiego sledztwa albo rozkminy z ostatnich dni na artykul tygodnia, z TEZA (`stan["teza_artykulu"]`) |
| `_slowa_tresci(x)` *(wewn.)* | — |
| `_zawez_do_tezy(card, stan, teza, przes)` *(wewn.)* | Karta lekkiego stanu OPISUJE WSZYSTKIE historie rozkminy (trzy przeczucia = trzy tematy); artykul tygodnia argumentuje |
| `_karta_artykulu(stan)` *(wewn.)* | (brief, karta dla pisarza) z zapisanego stanu sledztwa. |
| `_artykul_ze_sledztwa(conn, run_id)` *(wewn.)* | Artykul tygodnia z zapisanego sledztwa; None = nie ma kandydata albo |
| `_zakaz_artykulu(conn, run_id)` *(wewn.)* | Powod, dla ktorego artykulu NIE wolno pisac, albo pusty napis. |
| `_raport_sledztwa(stan)` *(wewn.)* | Raport jednego sledztwa do czytania przez czlowieka (spec §8, fala 1: bez |
| `_zapisz_raport(stan)` *(wewn.)* | — |
| `_katalog_ratunku()` *(wewn.)* | Katalog OBOK `ARTICLES_DIR`, nigdy w nim. |
| `_opublikuj(sciezka)` *(wewn.)* | Wystawia gotowy artykul, probujac wiecej niz raz. NIE JEST BRAMKA. |
| `_ramka(powod, brak, katalog)` *(wewn.)* | Ostrzezenie, ktore idzie na POCZATEK `.md`, a nie tylko obok niego. |
| `_zrodla(card)` *(wewn.)* | Sekcja `## Sources` — bez pytania bazy o nazwy zrodel. |
| `_ratuj_tekst(run_id, brief, card, draft, etap, exc, raport)` *(wewn.)* | Gotowy tekst na dysk, gdy budzet albo wylacznik przerywa PO pisaniu. |
| `_napisz_i_zapisz(conn, run_id, brief, card, evidence, wznowienie)` *(wewn.)* | Od bramki „warto pisac" do zapisu i grafiki — w epizodzie pamieci proceduralnej. |
| `_napisz_i_zapisz_tor(conn, run_id, brief, card, evidence, wznowienie, _stan)` *(wewn.)* | Od bramki „warto pisac" do zapisu i grafiki. |

### `seria.py` — serie tematyczne — cztery notki o jednym temacie, jedna na dobę; temat wybiera bank, nie plan

479 wierszy, 15 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_dzis()` *(wewn.)* | Doba w UTC. Ta sama podstawa, co przy wyborze pisarza w `stages.py`. |
| `_klucz(tekst)` *(wewn.)* | Postać faktu, po której wolno porównywać — po OBU stronach ta sama. |
| `punkty(fakt, terminy)` | Ile temat pasuje do faktu. Trafienie w `domain` liczy 3, w treść 1. |
| `zdatne(zapas, temat)` | Fakty na dany temat, od najlepiej dopasowanego, powyżej progu. |
| `mozliwe(zapas, pomijaj)` | Tematy, które ten bank wyżywi na CAŁĄ serię — od najlepiej zaopatrzonego. |
| `_pusty()` *(wewn.)* | — |
| `stan()` | Cały zapis o seriach. Uszkodzony plik czytamy jako pusty, nie jako błąd. |
| `_zapisz(d)` *(wewn.)* | Zapis atomowy z jedną kopią — dokładnie jak `_zapisz_indeks`. |
| `aktywna()` | Seria w toku, albo None. Skończona seria NIE jest aktywna. |
| `czesc_na_dzis(a)` | Numer części do wydania dziś (1..N), albo None. |
| `_ostatnia_godzina(wydane)` *(wewn.)* | Ile godzin minęło od ostatniej wydanej części. None, gdy nie wiadomo. |
| `propozycja(zapas)` | Część serii do napisania TERAZ — albo None. NIE ZAPISUJE NICZEGO. |
| `kandydaci_faktow(zapas, temat, unikaj_faktow)` | Fakty na temat serii, od najlepiej dopasowanego. NICZEGO NIE ZDEJMUJE. |
| `zapisz_czesc(temat, czesc, id_notki, otwarcie, fakt)` | Zapisuje, że część NAPRAWDĘ poszła w świat. Zakłada serię, gdy trzeba. |
| `kontekst(czesc, seria)` | To, co pisarz musi wiedzieć, żeby napisać CZĘŚĆ, a nie osobną notkę. |

### `norma.py` — licznik produkcji: ile agent wystawil wobec normy dziennej

1132 wierszy, 13 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `budzety_dzienne()` | Ile agent SOBIE ZALOZYL kazdego dnia — z pliku, nie z dzisiejszej konfiguracji. |
| `_data(dzien)` *(wewn.)* | „2026-08-30" -> datetime w UTC. `cichy_dzien` pyta o obiekt, nie napis. |
| `_poprawna_data(dzien)` *(wewn.)* | Czy da sie z tego zrobic date. Zepsuty wpis ma znikac, nie zabijac raport. |
| `wczytaj(dni)` | (zrobione, nieudane) — liczniki per dzien i rodzaj. |
| `slad_dziennika(zalozone)` | (najstarszy znany dzien, zbior dni z JAKIMKOLWIEK wpisem w dzienniku). |
| `_znak(ile, norma, prog_z)` *(wewn.)* | Jak daleko od planu NA TEN DZIEN. Sam PROCENT jest ten sam, co w `alarm.py`. |
| `dni_okna(dni, z_wpisami, zalozone, najstarszy)` | Wszystkie dni okna — TAKZE te, w ktorych nie wyszlo NIC. |
| `_komorka(ile, cel, wyciszony, ma_wpisy, w_toku, szacowany, cel_calodobowy)` *(wewn.)* | Jedna kratka tabeli. `cel is None` znaczy „planu nie znamy". |
| `przebiegow_dzis()` | Ile przebiegow agenta domknelo sie dzis. Zero, gdy bazy nie ma. |
| `godziny_przebiegow()` | Minuty od polnocy UTC, o ktorych systemd odpala agenta. |
| `przebiegow_naleznych(teraz)` | (ile przebiegow POWINNO juz oddac swoja czesc, ile ich jest na dobe). |
| `slad(dni)` | Gdzie dokladnie psuja sie publikacje — wg pozycji w serii i odstepu. |
| `main()` | — |

### `audyt_tematow.py` — audyt segmentu tematow na zywych danych: jedenascie etapow, od kanalow po zwrot do puli

310 wierszy, 4 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `etap(nr, nazwa)` | — |
| `werdykt(nazwa, stan, szczegol)` | — |
| `bank()` | — |
| `main()` | — |

### `przeglad_dnia.py` — caly lancuch jednego dnia bez wolania modelu: szukanie, bank z katami, powody odrzucen, notki

237 wierszy, 6 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `_dzien()` *(wewn.)* | — |
| `_naglowek(tekst)` *(wewn.)* | — |
| `_wpisy(dzien)` *(wewn.)* | — |
| `_bank()` *(wewn.)* | — |
| `_log_przebiegu(dzien)` *(wewn.)* | Linie decyzji z dziennika systemowego. Puste, gdy go nie ma. |
| `main()` | — |

### `audyt_researchu.py` — audyt segmentu researchu na zywych danych: dyskoveria, pobieranie, martwe hosty, karta dowodowa

196 wierszy, 3 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `etap(nr, nazwa)` | — |
| `werdykt(nazwa, stan, szczegol)` | — |
| `main()` | — |

### `audyt_systemu.py` — audyt CALEGO systemu na zywych danych: publikowanie, normy, komentarze, statystyki, artykul, pieniadze, pamiec

636 wierszy, 7 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `czy_pominiecie(rodzaj)` | Czy ten wpis jest pominieciem. Po KONCOWCE nazwy, nie po liscie nazw. |
| `policz_rodzaje(wpisy)` | (udane, nieudane, pominiete) — trzy liczniki, bo stany naprawde sa trzy. |
| `etap(nr, nazwa)` | — |
| `werdykt(nazwa, stan, szczegol)` | — |
| `dziennik()` | — |
| `dzien(w)` | — |
| `main()` | — |

### `wzajemnosc.py` — czy zaczepieni sie odwzajemniaja: liczy PO naszej akcji, osobno stan nieorzekalny

1433 wierszy, 25 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `wczytaj(nazwa)` | Wiersze pliku JSONL z katalogu danych. Uszkodzona linia nie kasuje reszty. |
| `_chwila(tekst)` *(wewn.)* | ISO-8601 na moment w UTC, bez strefy. Zwraca None zamiast rzucac. |
| `_nazwa(tekst)` *(wewn.)* | Nazwa wyswietlana do porownywania: male litery, jedna spacja. |
| `_uchwyt(tekst)` *(wewn.)* | Uchwyt do porownywania: male litery, same znaki alfanumeryczne. |
| `_licznik_z_chwili(kiedy, liczniki)` *(wewn.)* | Zapis `wzrost.jsonl` z tego samego momentu, co zrzut imienny — albo nic. |
| `zrzuty_czytelnikow()` | Zrzuty po kolei, KAZDY Z OCENA, CZY NIE JEST OKROJONY. |
| `czytelnicy()` | Uchwyt czytelnika -> co o nim wiemy ze zrzutow. |
| `kolejnosc(wpis, akcja)` | Czy czytelnik pojawil sie PO naszym dzialaniu, PRZED nim, czy nie wiadomo. |
| `okno_pomiaru()` | Od kiedy do kiedy w ogole widzimy, kto nas czyta. |
| `pokrycie()` | Ilu czytelnikow LICZY Substack, a ilu umiemy nazwac po imieniu. |
| `_pusty_kubel()` *(wewn.)* | Swiezy komplet licznikow. Funkcja, a nie stala: `dict(STALA)` kopiuje |
| `zaczepienia()` | Kogo zaczepilismy — osobno udane, nieudane i POMINIETE. |
| `odwzajemnienie()` | Ilu z zaczepionych pojawilo sie POTEM na naszej liscie czytelnikow. |
| `slepe_okno()` | O ile nasze najstarsze zaczepienie wyprzedza pierwszy zrzut czytelnikow. |
| `_reakcje()` *(wewn.)* | Zdarzenia `skutek` rozdzielone na kubelki plus licznik typow nieznanych. |
| `skad_przyszli()` | Ilu naszych czytelnikow zetknelo sie wczesniej z nasza trescia. |
| `_nasze_pozycje()` *(wewn.)* | Identyfikator wystawionej tresci -> rodzaj i chwila wystawienia. |
| `kanal_reakcji(reakcja, pozycje)` | Ktorego NASZEGO kanalu dotknal czlowiek — z CELU reakcji, nie z jej typu. |
| `opoznienia()` | Dwa rozne czasy, celowo NIE zsumowane w jeden. |
| `kanaly()` | Co poprzedzilo pojawienie sie czytelnika — osobowo i pozycyjnie. |
| `pomiar_oslepl()` | Czy w ogole mamy z czego liczyc wzajemnosc. |
| `_procent(licznik, mianownik)` *(wewn.)* | — |
| `naglowek()` | Jeden wiersz bez zrzutow albo cztery do szesciu. Liczby z mianownikiem. |
| `raport()` | Pelna odpowiedz na cztery pytania. Kazda liczba z mianownikiem. |
| `main()` | — |

### `migracja_okno_promocji.py` — jednorazowo: data publikacji z dziennika do kolejki promocji

97 wierszy, 2 funkcji na poziomie modułu, 0 klas

| funkcja | co robi |
|---|---|
| `daty_publikacji()` | Tytul artykulu -> data pierwszej udanej publikacji (YYYY-MM-DD). |
| `main()` | — |
