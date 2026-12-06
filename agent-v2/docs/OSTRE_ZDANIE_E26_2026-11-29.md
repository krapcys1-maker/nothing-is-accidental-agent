# E26 ostre zdanie i sporne tematy (29.11.2026, tylko NIE)

Właściciel 29.11: „ostrzej pisać, wynajdować kontrowersyjne tematy, być kontrowersyjnym, mieć swoje zdanie”, „mają być ostre,
kontrowersyjne, prowokujące tematy, coś co wzbudzi dyskusję, a nie miałkie”.

Powód w danych: notki drugiego konta mają 0,87 odpowiedzi na notkę, nasze 0,13; kanał Substacka promuje rozmowę.
Dotąd polecenie głosu mówiło wprost, że „contrarian take” nie jest wymagany, a sędzia banku, że „controversy is not required”.

## Co zmieniono

1. **E26 ostre zdanie** (`config.EKSPERYMENTY["ostre_zdanie"]`, 80% notek, 20% kontrola, 30.11.2026–10.01.2027): notka dostaje
   `stages.OSTRE_ZDANIE`: werdykt w pierwszym zdaniu, strona, z którą część czytelników się nie zgodzi, najmocniejszy zarzut
   w jednej klauzuli, bez asekuracji. Granice bez zmian: fakty prawdziwe, bez wyzwisk, bez cudzych motywów podanych jako fakt,
   bez polityki partyjnej. Bez promocji artykułu i części serii; MYŚL bierze udział.
2. **Spór w wyborze tematu śledztwa** (`sledztwo.WAGI_SPORU`, `MIN_ZRODEL_SPORU`): ten sam tani model, który daje kategorię,
   ocenia spór 0–2. Wynik razy 0,6 / 1,0 / 2,2. Historia z otwartym sporem (2) przechodzi bramkę już przy 2 serwisach
   (zwykle 4), bo na sucho takie historie miały 1–3 serwisy i odpadały, zanim waga coś zmieniła.
3. **Sędzia banku** (`prompts/bank.md`): wyżej fakty, o które ludzie się kłócą, niż komunikaty, z którymi nikt się nie spiera.

## Próba na sucho (29.11, kopia danych, nic na konto)

4 notki w ramieniu „on”, 4 w „off” (różne fakty). „On” otwierają werdyktem („Meta calls it a hallucination, the convenient
answer…”, „Texas just showed what voucher money buys: a seat, not a school day.”, „A chatbot is a mirror, not a friend.”).
Obcy czytelnik: wszystkie 8 biorą stronę, przy wszystkich miałby ochotę odpisać, żadna nie przekracza granic.
Spór na rankingach 4 ostatnich śledztw: wybrane wtedy tematy miały spór 0–1; historie ze sporem 2 odpadały na progu serwisów.

## Reguła z góry

Zmiana 6.12.2026 (właściciel: „wszystko na ostro, ton prowokatora, yolo”): udział 100%, bez grupy kontrolnej; nowy wspólny głos prowokatora (`prompts/glos_krotkich.md`), zaczepne komentarze i odpowiedzi, serie jako prowokacja, waga sporu 0,3/1,0/3,0. Reguła niżej dotyczy już tylko danych z 30.11–5.12.

Miara główna: odpowiedzi CZYTELNIKÓW pod notką po 72 h (kolumna `odp.czyt/n` w `eksperymenty.py`), ramię „on” wobec „off”.
Poprawka 6.12.2026: licznik Substacka wlicza nasze odpowiedzi; każda notka E26 z „2” miała jedną od czytelnika i jedną
naszą. `eksperymenty.py` odejmuje teraz nasze udane `odpowiedz` z `gdzie: note/c-<numer>`. Stan 6.12 po tym liczeniu:
„on” 0,33 odpowiedzi czytelników na notkę (15 notek), „off” 0,25 (4), przed E26 (16–29.11) 0,24 (38). Pomocnicza: wyświetlenia wobec tła
tygodnia (`eksperymenty.py --rodzaj notka --pole eksperyment:ostre_zdanie`). Ocena 10.01.2027 albo po 60 notkach w „on”.
- Zostawić 100%: odpowiedzi „on” co najmniej 2× „off” i wyświetlenia nie niższe niż 0,85× „off”.
- Wycofać: wyświetlenia „on” z górną granicą przedziału poniżej 1 albo zgłoszenia/wyciszenia konta.
- Inaczej: bez rozstrzygnięcia, decyzja właściciela.
Uwaga: przy 20% kontroli (ok. 3 notki tygodniowo) przedział dla „off” będzie szeroki; to świadomy wybór właściciela (ostro jak
najwięcej), test wykryje dopiero duży efekt.
