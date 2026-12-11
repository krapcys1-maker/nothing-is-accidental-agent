# -*- coding: utf-8 -*-
"""PROMOCJA REPO BADAWCZEGO (11.12.2026, NIE): `promocja_repo.py` i blok w `run.py`.

Bez pytesta, bez sieci, bez modelu (atrapy). Z korzenia repozytorium:
    NIA_TRYB=test PYTHONIOENCODING=utf-8 python agent-v2/tests/test_promocja_repo.py
"""
import json
import pathlib
import sys
import tempfile
from datetime import datetime, timezone
from unittest.mock import patch

sys.path.insert(0, "agent-v2")
import config          # noqa: E402
import promocja_repo as P   # noqa: E402
import stages          # noqa: E402

wyniki = {"ok": 0, "zle": 0}


def sprawdz(opis, warunek, szczegol=""):
    wyniki["ok" if warunek else "zle"] += 1
    print("  %s  %s%s" % ("OK  " if warunek else "BLAD", opis, "" if warunek else "   " + str(szczegol)[:300]))


def utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


README = """# Adaptive Agent Memory Research
## Current findings
### Every published lab program

| program | units | primary comparison | primary measure | difference | interval | state | direction status | read before citing |
|---|---|---|---|---|---|---|---|---|
| [TEXTCRAFT-SWAP](data/lab/autolab-textcraft-swap/README.md) | 240 | `retrieved_task` − `placebo` | solve rate | +0.250 | [+0.170, +0.330] | practical | open | [caveats (2)](x) |
| [TEXTCRAFT-SWAP](data/lab/autolab-textcraft-swap/README.md) | 240 | `mismatched_target` − `placebo` | solve rate | +0.029 | [-0.052, +0.110] | equivalent | closed | [caveats (2)](x) |
| [ALF-RULE](data/lab/autolab-alf-rule/README.md) | 300 | `type_rule` − `placebo` | solve rate | +0.067 | [-0.000, +0.134] | inconclusive | open | [c](x) |
| [ALF-SELF](data/lab/autolab-alf-self/README.md) | 300 | `retrieved_self` − `placebo` | solve rate | +0.177 | [+0.111, +0.242] | positive | open | [c](x) |
| [STATE-COMPATIBILITY-V2](data/lab/state-compatibility-v2/README.md) | 100 | `gate` − `placebo` | solve rate | +0.300 | [+0.100, +0.500] | positive | open | [c](x) |

## Side studies
| [NOT-A-ROW](x) | 1 | a | b | +1 | [+1, +2] | positive | open | c |
"""

print("=== 1. kiedy nalezna ===")
sprawdz("sroda: nie", not P.nalezna(utc(2026, 12, 9, 18), {})[0])
sprawdz("czwartek 15:59 UTC: nie", not P.nalezna(utc(2026, 12, 10, 15, 59), {})[0])
sprawdz("czwartek 16:00 UTC: tak", P.nalezna(utc(2026, 12, 10, 16, 0), {})[0])
sprawdz("piatek nadrabia nieudany czwartek", P.nalezna(utc(2026, 12, 11, 11), {"tydzien": "2026-W49"})[0])
sprawdz("ten sam tydzien ISO juz zrobiony: nie", not P.nalezna(utc(2026, 12, 13, 21), {"tydzien": "2026-W50"})[0])
sprawdz("trzy proby w tygodniu wyczerpuja tydzien", not P.nalezna(utc(2026, 12, 11, 11), {"proby": {"2026-W50": 3}})[0]
        and P.nalezna(utc(2026, 12, 11, 11), {"proby": {"2026-W50": 2}})[0])
sprawdz("nastepny czwartek znow nalezny", P.nalezna(utc(2026, 12, 17, 17), {"tydzien": "2026-W50"})[0])

print("=== 2. tabela wynikow z README ===")
T = P.tabela_wynikow(README)
sprawdz("cztery wiersze; badanie zgodnosci stanu (state-compatibility) i tabela spoza bloku odpadaja",
        [w["program"] for w in T] == ["TEXTCRAFT-SWAP", "TEXTCRAFT-SWAP", "ALF-RULE", "ALF-SELF"], [w["program"] for w in T])
sprawdz("liczby i stan czytane z wiersza (minus unicode w porownaniu zamieniony)",
        T[0]["roznica"] == 0.25 and T[0]["przedzial"] == [0.17, 0.33] and T[0]["stan"] == "practical"
        and T[0]["porownanie"] == "retrieved_task - placebo" and T[1]["przedzial"][0] == -0.052, T[0])
sprawdz("brak bloku = pusta tabela", P.tabela_wynikow("# nic") == [])

print("=== 3. wybor wyniku ===")
w, r = P.wybierz_wynik(T, {})
sprawdz("pierwsze uruchomienie: pierwsza WYGRANA z tabeli, nie oglaszana jako nowa", w["program"] == "TEXTCRAFT-SWAP" and r == "Z_TABELI", (w, r))
w, r = P.wybierz_wynik(T, {"widziane_programy": ["TEXTCRAFT-SWAP", "ALF-RULE"]})
sprawdz("program spoza widzianych = NOWY_WYNIK", w["program"] == "ALF-SELF" and r == "NOWY_WYNIK", (w, r))
w, r = P.wybierz_wynik(T, {"widziane_programy": ["TEXTCRAFT-SWAP", "ALF-RULE", "ALF-SELF"],
                           "promowane": [{"program": "TEXTCRAFT-SWAP"}]})
sprawdz("bez nowosci: jeszcze nie promowany", w["program"] == "ALF-SELF" and r == "Z_TABELI", w)
w, r = P.wybierz_wynik(T, {"widziane_programy": ["TEXTCRAFT-SWAP", "ALF-RULE", "ALF-SELF"],
                           "promowane": [{"program": "ALF-SELF"}, {"program": "TEXTCRAFT-SWAP"}]})
sprawdz("wszystko juz bylo: najdawniej promowany", w["program"] == "ALF-SELF", w)
sprawdz("nierozstrzygniety/rownowazny nigdy nie jest glownym wynikiem",
        P.wybierz_wynik([x for x in T if x["stan"] not in P.STANY_WYGRANEJ], {}) == (None, ""))

print("=== 4. karta ===")
K = P.karta(T[0], T, "NOWY_WYNIK", ["2026-12-09 rule_v2: arms on a local model"], "Question: does X help?\n## Caveats\n- one model")
sprawdz("punkty procentowe liczy kod: +0.250 -> +25.0 (17.0 do 33.0)", "+25.0 percentage points (95% interval +17.0 to +33.0)" in K, K[:400])
sprawdz("kontrola bez efektu oznaczona jako NIE efekt", "mismatched_target - placebo: +2.9" in K and "NOT an effect" in K)
sprawdz("commity i pakiet w karcie", "arms on a local model" in K and "## Caveats" in K)

print("=== 5. sprawdzenie notki kodem ===")
DOBRA = ("Retrieved walkthroughs beat a same-length placebo by 25 points in our TextCraft lab, 240 units. "
         "Walkthroughs for the wrong target did nothing. Most agent-memory demos never run that second test. "
         "We publish every game, interval and caveat. Check our numbers, or tell us why the placebo is wrong.")
sprawdz("dobra notka przechodzi", P.sprawdz_notke(DOBRA, K) == [], P.sprawdz_notke(DOBRA, K))
sprawdz("bez we/our: odrzucona (uczciwosc kodem)",
        any("OUR" in b for b in P.sprawdz_notke(DOBRA.replace("our ", "the ").replace("We ", "They ").replace("tell us", "say"), K)))
sprawdz("'proves': odrzucona", any("prove" in b for b in P.sprawdz_notke(DOBRA.replace("did nothing", "proves nothing"), K)))
sprawdz("liczba spoza karty: odrzucona", any("40" in b for b in P.sprawdz_notke(DOBRA.replace("25 points", "40 points"), K)))
sprawdz("zaokraglenie z karty przechodzi (17 z +17.0, 2.9 z +2.9, 240 jednostek)",
        P.liczby_spoza("from 17 to 33 points, 2.9 for the control, 240 units", K) == [])
sprawdz("surowy ulamek, ktorego karta nie podaje (0.25), nie przechodzi", P.liczby_spoza("0.25 of games", K) == ["0.25"])
sprawdz("link w tekscie: odrzucona", any("link" in b for b in P.sprawdz_notke(DOBRA + " github.com/x", K)))
sprawdz("nazwa badania zgodnosci stanu w tekscie: odrzucona",
        any("study" in b for b in P.sprawdz_notke(DOBRA.replace("TextCraft", "state compatibility"), K)))
_tmpz = pathlib.Path(tempfile.mkdtemp()) / "zakazane.txt"
_tmpz.write_text("# komentarz\ntajny[- ]?term\n", encoding="utf-8")
with patch.object(P, "_ZAKAZANE_PLIK", _tmpz):
    _wz = P._wzorce_zakazane()
sprawdz("prywatny plik dokleja wlasne wzorce; nazwa badania zostaje; komentarz pominiety",
        _wz.search("about tajny-term") and _wz.search("State_Compatibility v2") and not _wz.search("komentarz"))
with patch.object(P, "_ZAKAZANE_PLIK", pathlib.Path(tempfile.mkdtemp()) / "brak.txt"):
    sprawdz("bez prywatnego pliku: filtr na samej nazwie badania", P._wzorce_zakazane().pattern == r"(?:state[\s_-]*compatib)")
sprawdz("za krotka: odrzucona", any("length" in b for b in P.sprawdz_notke("We beat placebo by 25 points.", K)))
sprawdz("z_linkiem dokleja adres repo na koncu", P.z_linkiem("x").endswith("\n\n" + P.URL_REPO))

print("=== 6. pisanie: jedna poprawka i wybor pracy ===")
PRACE = [{"id": "2612.1", "tytul": "MemCtrl", "abstrakt": "Users control memory; 12 participants.", "data": "2026-12-10"}]
odp = []
wolania = []


def atrapa_call(purpose, system, user, **k):
    wolania.append((purpose, user))
    return odp.pop(0)


with patch("llm.call", atrapa_call):
    odp[:] = [json.dumps({"note": DOBRA.replace("25 points", "41 points"), "paper": 0}),
              json.dumps({"note": DOBRA + " MemCtrl asked 12 participants; we asked 240 units.", "paper": 1})]
    n = P.napisz(K, PRACE, conn=None, run_id=None)
sprawdz("pierwszy szkic z liczba spoza karty -> poprawka z lista bledow", len(wolania) == 2 and "41" in wolania[1][1]
        and "numbers not in the card" in wolania[1][1], [w[0] for w in wolania])
sprawdz("liczba z abstraktu wybranej pracy dozwolona; praca zapamietana", n["bledy"] == [] and n["praca"]["id"] == "2612.1", n)
sprawdz("cel wywolania = promocja_repo, model z config", wolania[0][0] == "promocja_repo" and n["model"] == str(config.MODEL_FOR["promocja_repo"]))
wolania.clear()
with patch("llm.call", atrapa_call):
    odp[:] = [json.dumps({"note": "Short.", "paper": 0}), json.dumps({"note": "Still short.", "paper": 9})]
    n = P.napisz(K, PRACE, conn=None, run_id=None)
sprawdz("dwa zle szkice: bledy zostaja, praca spoza listy = brak", n["bledy"] and n["praca"] is None and len(wolania) == 2, n)

print("=== 7. prompt ===")
pr = stages._prompt("promocja_repo.md", karta="card {with braces}", prace="none")
glos = (config.PROMPTS_DIR / "glos_krotkich.md").read_text(encoding="utf-8")
sprawdz("prompt zaczyna sie od wspolnego glosu prowokatora", pr.startswith(glos[:200]))
sprawdz("karta z klamrami nie psuje formatowania; JSON w instrukcji ma pojedyncze klamry",
        "card {with braces}" in pr and '{"note": "the note text"' in pr)
sprawdz("prompt kaze mowic 'we' i zabrania linkow", "IT IS OURS" in pr and "Do not put any link" in pr)

print("=== 8. GitHub i arXiv (atrapy) ===")


class Odp:
    def __init__(self, dane=None, tekst="", tresc=b""):
        self._d, self.text, self.content = dane, tekst, tresc

    def json(self):
        return self._d


COMMITY = [{"sha": "c3", "commit": {"message": "Merge pull request #1", "author": {"date": "2026-12-09T10:00:00Z"}}},
           {"sha": "c2", "commit": {"message": "rule_v2: arms on a local model\n\nbody", "author": {"date": "2026-12-09T09:00:00Z"}}},
           {"sha": "c1b", "commit": {"message": "state_compatibility: new run", "author": {"date": "2026-12-08T09:00:00Z"}}},
           {"sha": "c1a", "commit": {"message": "Current findings: update from the published lab packages", "author": {"date": "2026-12-08T08:00:00Z"}}},
           {"sha": "c0", "commit": {"message": "old work", "author": {"date": "2026-12-01T09:00:00Z"}}}]
with patch.object(P, "_get", lambda url, **k: Odp(COMMITY)):
    c, sha = P.commity_od("c0")
sprawdz("commity: bez merge, bez automatycznych aktualizacji, bez badania zgodnosci stanu, do ostatniego widzianego",
        c == ["2026-12-09 rule_v2: arms on a local model"] and sha == "c3", (c, sha))

ATOM = b"""<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom">
<entry><id>http://arxiv.org/abs/2612.0009v1</id><published>2026-12-11T15:07:23Z</published>
<title>Wind forecasting agents</title><summary>Agentic, with a memory buffer.</summary></entry>
<entry><id>http://arxiv.org/abs/2612.0001v1</id><published>2026-12-10T15:07:23Z</published>
<title>MemCtrl:  Do users control
 memory?</title><summary>We study users.</summary></entry>
<entry><id>http://arxiv.org/abs/2612.0002v1</id><published>2026-12-09T15:07:23Z</published>
<title>A state-compatibility gate</title><summary>x</summary></entry>
<entry><id>http://arxiv.org/abs/2611.0003v1</id><published>2026-11-01T15:07:23Z</published>
<title>Old paper</title><summary>x</summary></entry></feed>"""
with patch.object(P, "_get", lambda url, **k: Odp(tresc=ATOM)):
    pr_ = P.prace_arxiv(utc(2026, 12, 11, 12))
sprawdz("arXiv: tylko swieze, bez badania zgodnosci stanu, tytul bez nowych linii, id z adresu",
        [p["id"] for p in pr_] == ["2612.0001v1", "2612.0009v1"] and pr_[0]["tytul"] == "MemCtrl: Do users control memory?", pr_)

print("=== 9. blok: na sucho, publikacja, porazki ===")
tmp = pathlib.Path(tempfile.mkdtemp())
stary_stan = P.STAN
P.STAN = tmp / "promocja_repo.json"
DANE = {"tabela": T, "wynik": T[0], "rodzaj": "Z_TABELI", "commity": [], "sha": "c3", "prace": PRACE, "karta": K}
publikacje = []


def atrapa_wystaw(tekst, **k):
    publikacje.append((tekst, k))
    return {"wyslane": True, "id": 777}


import browser  # noqa: E402
try:
    with patch.object(P, "przygotuj", lambda *a: dict(DANE)) as _p:
        sprawdz("nie czwartek: nic nie robi (bez modelu)", P.blok(None, None, True, teraz=utc(2026, 12, 9, 18)) is None
                and not P.STAN.exists())
        with patch.object(P, "napisz", lambda *a, **k: {"tekst": DOBRA, "praca": None, "bledy": [], "model": "m"}):
            w = P.blok(None, None, False, teraz=utc(2026, 12, 10, 17))
            sprawdz("na sucho: tekst z linkiem, nic nie wystawione, stan nietkniety",
                    w["tekst"].endswith(P.URL_REPO) and not publikacje and not P.STAN.exists(), w)
            with patch.object(browser, "wystaw_notke", atrapa_wystaw), patch.object(P, "metryki", lambda: {"gwiazdki": 10}):
                w = P.blok(None, None, True, teraz=utc(2026, 12, 10, 17))
            st = json.loads(P.STAN.read_text(encoding="utf-8"))
            sprawdz("publikacja: typ REPO, ramie promocja_repo, link na koncu", publikacje and publikacje[0][1]["typ"] == "REPO"
                    and publikacje[0][1]["pomiar"]["eksperymenty"] == {"promocja_repo": "on"}
                    and publikacje[0][0].endswith("\n\n" + P.URL_REPO), publikacje)
            sprawdz("stan po publikacji: tydzien zamkniety, program promowany, widziane, sha, metryki",
                    st["tydzien"] == "2026-W50" and st["promowane"][0]["program"] == "TEXTCRAFT-SWAP"
                    and st["promowane"][0]["id_notki"] == 777 and "ALF-SELF" in st["widziane_programy"]
                    and st["ostatni_sha"] == "c3" and st["metryki"][0]["gwiazdki"] == 10 and st["proby"]["2026-W50"] == 1, st)
            sprawdz("ten sam tydzien drugi raz: nic", P.blok(None, None, True, teraz=utc(2026, 12, 11, 17)) is None and len(publikacje) == 1)
        P.STAN.unlink()
        with patch.object(P, "napisz", lambda *a, **k: {"tekst": "x", "praca": None, "bledy": ["length"], "model": "m"}), \
                patch.object(browser, "wystaw_notke", atrapa_wystaw):
            w = P.blok(None, None, True, teraz=utc(2026, 12, 10, 17))
        st = json.loads(P.STAN.read_text(encoding="utf-8"))
        sprawdz("odrzucona przez sprawdzenie: nie wystawia, proba policzona, tydzien otwarty",
                len(publikacje) == 1 and st["proby"]["2026-W50"] == 1 and "tydzien" not in st and w["wyslane"] is False, st)
        with patch.object(P, "napisz", lambda *a, **k: {"tekst": DOBRA, "praca": None, "bledy": [], "model": "m"}), \
                patch.object(browser, "wystaw_notke", lambda t, **k: {"wyslane": False, "blad": "x"}):
            P.blok(None, None, True, teraz=utc(2026, 12, 10, 21))
        st = json.loads(P.STAN.read_text(encoding="utf-8"))
        sprawdz("nieudana publikacja: tydzien nadal otwarty (nadrobi nastepny przebieg)", "tydzien" not in st and st["proby"]["2026-W50"] == 2, st)
finally:
    P.STAN = stary_stan

print("=== 10. wpiecie w przebieg i format w statystykach ===")
run_src = pathlib.Path("agent-v2/run.py").read_text(encoding="utf-8")
sprawdz("blok 'promocja repo' zaraz po notce z zycia", '("notka z zycia", zycie), ("promocja repo", repo),' in run_src)
i = run_src.find("def repo() -> None:")
sprawdz("najpierw tanie 'nalezna', dopiero potem rytm (bez odsypiania w zwykle dni)",
        0 < run_src.find("promocja_repo.nalezna", i) < run_src.find("rytm(", i))
import co_dziala  # noqa: E402
sprawdz("co_dziala: notka REPO to osobny format, nie odniesienie",
        co_dziala.format_notki({"typ": "REPO", "rodzaj": "notka"}, set()) == "repo")

print("\n=== WYNIK: %d zdanych, %d oblanych ===" % (wyniki["ok"], wyniki["zle"]))
sys.exit(1 if wyniki["zle"] else 0)
