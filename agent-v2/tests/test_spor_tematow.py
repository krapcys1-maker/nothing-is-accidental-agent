# -*- coding: utf-8 -*-
"""SPOR W WYBORZE TEMATU (29.11.2026, NIE): `sledztwo.WAGI_SPORU`, `_spor`, `wybierz_historie`, E26 w notkach.

Bez pytesta, bez sieci, bez modelu (atrapy). Z korzenia repozytorium:
    NIA_TRYB=test PYTHONIOENCODING=utf-8 python agent-v2/tests/test_spor_tematow.py
"""
import pathlib
import sys
from unittest.mock import patch

sys.path.insert(0, "agent-v2")
import config    # noqa: E402
import sledztwo  # noqa: E402
import stages    # noqa: E402

wyniki = {"ok": 0, "zle": 0}


def sprawdz(opis, warunek, szczegol=""):
    wyniki["ok" if warunek else "zle"] += 1
    print("  %s  %s%s" % ("OK  " if warunek else "BLAD", opis, "" if warunek else "   " + str(szczegol)[:200]))


print("=== 1. ocena sporu ===")
sprawdz("wagi: bez sporu w dol, otwarty spor wyraznie w gore", sledztwo.WAGI_SPORU == {0: 0.6, 1: 1.0, 2: 2.2} and sledztwo.MIN_ZRODEL_SPORU == 2)
sprawdz("_spor: 0/1/2 i napisy cyfr przechodza", [sledztwo._spor(x) for x in (0, 1, 2, "2")] == [0, 1, 2, 2])
sprawdz("_spor: brak, smieci i spoza zakresu = 1 (bez wplywu)",
        [sledztwo._spor(x) for x in (None, "duzo", 5, -1, [])] == [1, 1, 1, 1, 1])

print("=== 2. spor zmienia kolejnosc w wyborze historii ===")
H = [{"miejsce": 1, "tytul": "Big announcement"}, {"miejsce": 2, "tytul": "Fight over who is right"}]
KAT = {1: {"kategoria": "BADANIA", "zapytanie": "a", "klucze": [], "spor": 0},
       2: {"kategoria": "BADANIA", "zapytanie": "b", "klucze": [], "spor": 2}}
with patch.object(sledztwo, "kategorie_historii", lambda *a, **k: KAT), \
        patch.object(sledztwo, "ocena_historii", lambda h, *a, **k: (True, "")), \
        patch.object(sledztwo, "zasieg_historii", lambda h: 10 if h["miejsce"] == 1 else 6), \
        patch.object(sledztwo, "ostatnie_kategorie", lambda *a, **k: []):
    wyb, ranking = sledztwo.wybierz_historie([dict(h) for h in H])
sprawdz("historia z otwartym sporem (6 serwisow) wygrywa z komunikatem (10 serwisow)",
        wyb and wyb["miejsce"] == 2, [(r.get("miejsce"), r.get("wynik"), r.get("spor")) for r in ranking])
sprawdz("ranking niesie ocene sporu", all("spor" in r for r in ranking if r.get("ok")), ranking)
KAT1 = {n: dict(v, spor=1) for n, v in KAT.items()}
with patch.object(sledztwo, "kategorie_historii", lambda *a, **k: KAT1), \
        patch.object(sledztwo, "ocena_historii", lambda h, *a, **k: (True, "")), \
        patch.object(sledztwo, "zasieg_historii", lambda h: 10 if h["miejsce"] == 1 else 6), \
        patch.object(sledztwo, "ostatnie_kategorie", lambda *a, **k: []):
    wyb1, _ = sledztwo.wybierz_historie([dict(h) for h in H])
sprawdz("KONTRDOWOD: przy rownym sporze wygrywa wieksza historia", wyb1 and wyb1["miejsce"] == 1)
src = pathlib.Path("agent-v2/sledztwo.py").read_text(encoding="utf-8")
sprawdz("polecenie kategorii pyta o spor", '"spor": 0 if nobody argues about it' not in src and "\\\"spor\\\": 0 if nobody argues" in src)

print("=== 2b. bramka dla otwartego sporu ===")
H3 = [{"miejsce": 1, "tytul": "Announcement"}, {"miejsce": 2, "tytul": "Voters fight data centres"}]
K3 = {1: {"kategoria": "FIRMY_WLADZA", "zapytanie": "", "klucze": [], "spor": 1},
      2: {"kategoria": "SPOLECZENSTWO", "zapytanie": "", "klucze": [], "spor": 2}}
_serw = {1: 7, 2: 3}
with patch.object(sledztwo, "kategorie_historii", lambda *a, **k: K3),         patch.object(sledztwo, "zrodla_historii", lambda h: [{"host": "h%d.com" % i, "url": "https://h%d.com/%d" % (i, h["miejsce"])} for i in range(_serw[h["miejsce"]])]),         patch.object(sledztwo, "zasieg_historii", lambda h: _serw[h["miejsce"]]),         patch.object(sledztwo, "_rekordy", lambda *a, **k: []),         patch.object(sledztwo, "ostatnie_kategorie", lambda *a, **k: []):
    wyb3, rank3 = sledztwo.wybierz_historie([dict(h) for h in H3])
sprawdz("spor 2 z 3 serwisami przechodzi bramke i wygrywa z komunikatem z 7", wyb3 and wyb3["miejsce"] == 2,
        [(r.get("miejsce"), r.get("ok"), r.get("powod"), r.get("wynik")) for r in rank3])
K4 = {n: dict(v, spor=1) for n, v in K3.items()}
with patch.object(sledztwo, "kategorie_historii", lambda *a, **k: K4),         patch.object(sledztwo, "zrodla_historii", lambda h: [{"host": "h%d.com" % i, "url": "https://h%d.com/%d" % (i, h["miejsce"])} for i in range(_serw[h["miejsce"]])]),         patch.object(sledztwo, "zasieg_historii", lambda h: _serw[h["miejsce"]]),         patch.object(sledztwo, "_rekordy", lambda *a, **k: []),         patch.object(sledztwo, "ostatnie_kategorie", lambda *a, **k: []):
    _, rank4 = sledztwo.wybierz_historie([dict(h) for h in H3])
sprawdz("KONTRDOWOD: bez sporu 3 serwisy odpadaja na progu 4",
        any(r.get("miejsce") == 2 and not r.get("ok") for r in rank4), rank4)

print("=== 3. bank i E26 ===")
bank = pathlib.Path("agent-v2/prompts/bank.md").read_text(encoding="utf-8")
sprawdz("sedzia banku woli tematy sporne", "findings people argue about" in bank and "neither\ncontroversy" not in bank)
e = config.EKSPERYMENTY.get("ostre_zdanie") or {}
sprawdz("E26 w konfiguracji od 30.11", e.get("od") == "2026-11-30" and 0 < e.get("udzial", 0) <= 1, e)
sprawdz("polecenie ostrego zdania: werdykt, strona sporu, granice", all(x in stages.OSTRE_ZDANIE for x in (
    "take a side", "Open with your verdict", "no insults", "no partisan politics", "The facts stay exactly")))
st = pathlib.Path("agent-v2/stages.py").read_text(encoding="utf-8")
sprawdz("note() dokleja polecenie w ramieniu on", 'if (wariant or {}).get("ostre"):\n        prompt = prompt + OSTRE_ZDANIE' in st)
sprawdz("ramie do dziennika i bez promocji/czesci serii",
        '("ostre_zdanie", _ramie_ostre)) if r}' in st and 'if typ != "ARTYKUL" and not seria_kontekst:\n            _ramie_ostre = ramie("ostre_zdanie", od + nr)' in st)
print("\n=== WYNIK: %d zdanych, %d oblanych ===" % (wyniki["ok"], wyniki["zle"]))
sys.exit(1 if wyniki["zle"] else 0)
