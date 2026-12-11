# -*- coding: utf-8 -*-
"""PROMOCJA REPO BADAWCZEGO WLASCICIELA (11.12.2026, decyzja wlasciciela, tylko NIE).

Raz w tygodniu jedna notka o repozytorium
https://github.com/krapcys1-maker/adaptive-agent-memory-research — co w nim nowego,
jeden wynik z opublikowanych pakietow laboratorium i, jesli pasuje, swieza praca
z arXiv o pamieci agentow/LLM zestawiona z tym wynikiem.

DECYZJE WLASCICIELA (11.12.2026):
- notka mowi „we/our" — to nasze repo, nie niezalezna recenzja; link laczy marke
  z kontem GitHub wlasciciela i to jest swiadome;
- nic z badania zgodnosci stanu: pakiety `state-compatibility` i wszystko, co je
  wspomina, jest odfiltrowane, zanim trafi do modelu (zasada wlasciciela o prywatnym
  mechanizmie). Dodatkowe zakazane wzorce (po jednym regeksie w wierszu) czyta z
  prywatnego pliku `prywatne/promocja_repo_zakazane.txt`, ignorowanego przez git;
  bez niego filtr dziala na samej nazwie badania;
- repo tylko CZYTAMY (publiczne API GitHuba, bez tokenu) — nic w nim nie zmieniamy.

KIEDY: od czwartku 16:00 UTC (18:00 w Rumunii zima) w kazdym przebiegu dnia, az
notka tego tygodnia ISO wyjdzie. Nieudany czwartek nadrabia piatek albo weekend.

FAKTY PILNUJE KOD, NIE PROSBA W PROMPCIE (`sprawdz_notke`): kazda liczba w notce
musi stac w karcie, notka musi miec „we/our/us", nie moze mowic „prove(s)",
nie moze wspominac badania zgodnosci stanu i nie niesie wlasnych adresow — link do repo dokleja kod.

Koszt: jedno wywolanie Flasha (+ najwyzej jedna poprawka), GitHub i arXiv za darmo.

Reczne uruchomienie (z korzenia repo):
    python agent-v2/promocja_repo.py            # na sucho: pokazuje karte i notke, nic nie wystawia
    python agent-v2/promocja_repo.py --wymus    # j.w., ale bez sprawdzania dnia tygodnia
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import config
import stages

REPO = "krapcys1-maker/adaptive-agent-memory-research"
URL_REPO = "https://github.com/" + REPO
API = "https://api.github.com/repos/" + REPO
SUROWE = "https://raw.githubusercontent.com/" + REPO + "/main/"
ARXIV = "https://export.arxiv.org/api/query"

STAN = config.DATA_DIR / "promocja_repo.json"

DZIEN_TYGODNIA = 3          # czwartek (poniedzialek = 0)
OD_GODZINY_UTC = 16
PROB_NA_TYDZIEN = 3         # tyle przebiegow z wywolaniem modelu na tydzien, potem koniec do nastepnego
DNI_ARXIV = 14
SLOW_MIN, SLOW_MAX = 30, 95

# BADANIE ZGODNOSCI STANU NIE WYCHODZI. Wszystko, co pasuje, odpada PRZED modelem — z commitow,
# z tabeli wynikow i z prac z arXiv — oraz jeszcze raz na gotowej notce.
_ZAKAZANE_PLIK = config.AGENT_DIR / "prywatne" / "promocja_repo_zakazane.txt"


def _wzorce_zakazane() -> "re.Pattern[str]":
    wzorce = [r"state[\s_-]*compatib"]
    try:
        wzorce += [w.strip() for w in _ZAKAZANE_PLIK.read_text(encoding="utf-8").splitlines()
                   if w.strip() and not w.startswith("#")]
    except OSError:
        pass
    return re.compile("|".join("(?:%s)" % w for w in wzorce), re.I)


_ZAKAZANY_TEMAT = _wzorce_zakazane()
_MY = re.compile(r"\b(we|our|ours|us)\b", re.I)
_ZAKAZANE = re.compile(r"\bprov(e|es|ed|en|ing)\b|\bproof\b|\bguarantee", re.I)
_URL = re.compile(r"https?://\S+|\bwww\.\S+|\bgithub\.com/\S*", re.I)
_LICZBA = re.compile(r"(?<![\w.])[-+−]?\d+(?:[.,]\d+)?")
_POMIJANE_COMMITY = re.compile(r"^(Merge pull request|Merge branch|Current findings: update)", re.I)

STANY_WYGRANEJ = ("practical", "positive")

# Bez „memory-augmented" i „experience replay": proba 11.12 lapala nimi handel wysokiej czestotliwosci
# (RL) i segmentacje wideo. Pamiec ma stac obok agenta albo modelu jezykowego w samym abstrakcie.
ZAPYTANIE_ARXIV = ('(abs:"agent memory" OR abs:"agentic memory" OR abs:"LLM memory" OR abs:"experience memory" '
                   'OR abs:"long-term memory" OR abs:"episodic memory" OR abs:"memory retrieval") '
                   'AND (abs:"LLM agent" OR abs:"LLM agents" OR abs:"language model agent" '
                   'OR abs:"language agents" OR abs:"large language model")')


# --------------------------------------------------------------------------- stan

def wczytaj_stan() -> dict[str, Any]:
    try:
        return json.loads(STAN.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def zapisz_stan(stan: dict[str, Any]) -> None:
    STAN.parent.mkdir(parents=True, exist_ok=True)
    STAN.write_text(json.dumps(stan, ensure_ascii=False, indent=1), encoding="utf-8")


def tydzien(teraz: datetime) -> str:
    rok, nr, _ = teraz.isocalendar()
    return "%d-W%02d" % (rok, nr)


def nalezna(teraz: datetime, stan: dict[str, Any]) -> tuple[bool, str]:
    """Czy w tym przebiegu wolno pisac notke promujaca repo — i dlaczego nie."""
    if teraz.weekday() < DZIEN_TYGODNIA or (teraz.weekday() == DZIEN_TYGODNIA
                                            and teraz.hour < OD_GODZINY_UTC):
        return False, "jeszcze nie czwartek 16:00 UTC"
    t = tydzien(teraz)
    if stan.get("tydzien") == t:
        return False, "notka tego tygodnia juz wyszla"
    if int((stan.get("proby") or {}).get(t, 0)) >= PROB_NA_TYDZIEN:
        return False, "wyczerpane proby w tym tygodniu (%d)" % PROB_NA_TYDZIEN
    return True, ""


# --------------------------------------------------------------------------- dane z GitHuba

def _get(url: str, **params: Any) -> Any:
    import httpx
    r = httpx.get(url, params=params or None, timeout=30, follow_redirects=True,
                  headers={"User-Agent": "research-notes-bot", "Accept": "application/vnd.github+json"})
    r.raise_for_status()
    return r


def commity_od(ostatni_sha: str | None, ile: int = 40) -> tuple[list[str], str | None]:
    """Pierwsze linie commitow od `ostatni_sha` (bez merge'y, automatycznych aktualizacji i badania zgodnosci stanu)."""
    dane = _get(API + "/commits", per_page=ile).json()
    najnowszy = dane[0]["sha"] if dane else ostatni_sha
    wiersze = []
    for c in dane:
        if ostatni_sha and c.get("sha") == ostatni_sha:
            break
        tytul = str(((c.get("commit") or {}).get("message") or "")).split("\n")[0].strip()
        if not tytul or _POMIJANE_COMMITY.match(tytul) or _ZAKAZANY_TEMAT.search(tytul):
            continue
        data = str(((c.get("commit") or {}).get("author") or {}).get("date") or "")[:10]
        wiersze.append("%s %s" % (data, tytul[:160]))
    return wiersze, najnowszy


def _liczba(s: str) -> float | None:
    try:
        return float(s.replace("−", "-").replace("+", ""))
    except ValueError:
        return None


def tabela_wynikow(readme: str) -> list[dict[str, Any]]:
    """Wiersze tabeli „Every published lab program" z README (blok generowany kodem laboratorium)."""
    poczatek = readme.find("### Every published lab program")
    if poczatek < 0:
        return []
    out = []
    for linia in readme[poczatek:].splitlines()[1:]:
        if linia.startswith("#") or linia.startswith("<!--"):
            break
        if not linia.startswith("| ["):
            continue
        kom = [k.strip() for k in linia.strip().strip("|").split("|")]
        if len(kom) < 8:
            continue
        m = re.match(r"\[([^\]]+)\]\(([^)]+)\)", kom[0])
        if not m:
            continue
        przedzial = re.findall(r"[-+−]?\d+(?:\.\d+)?", kom[5])
        roznica = _liczba(kom[4])
        if roznica is None or len(przedzial) < 2:
            continue
        wiersz = {"program": m.group(1), "sciezka": m.group(2), "jednostki": kom[1],
                  "porownanie": kom[2].replace("`", "").replace("−", "-"), "miara": kom[3],
                  "roznica": roznica, "przedzial": [_liczba(przedzial[0]), _liczba(przedzial[1])],
                  "stan": kom[6].lower()}
        if _ZAKAZANY_TEMAT.search(linia):
            continue
        out.append(wiersz)
    return out


def pakiet(sciezka: str, limit: int = 3500) -> str:
    """Pytanie badawcze i zastrzezenia z README pakietu (tekst, bez badania zgodnosci stanu)."""
    try:
        tekst = _get(SUROWE + sciezka.split("#")[0]).text
    except Exception:                                       # noqa: BLE001 — karta bez pakietu tez jest karta
        return ""
    linie = [l for l in tekst.splitlines() if not _ZAKAZANY_TEMAT.search(l)]
    return "\n".join(linie)[:limit]


# --------------------------------------------------------------------------- arXiv

def prace_arxiv(teraz: datetime, ile: int = 20) -> list[dict[str, str]]:
    """Swieze prace o pamieci agentow/LLM z ostatnich `DNI_ARXIV` dni (tytul, abstrakt, id)."""
    r = _get(ARXIV, search_query=ZAPYTANIE_ARXIV, sortBy="submittedDate",
             sortOrder="descending", max_results=ile)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    granica = (teraz - timedelta(days=DNI_ARXIV)).strftime("%Y-%m-%d")
    out = []
    for e in ET.fromstring(r.content).findall("a:entry", ns):
        tytul = " ".join((e.findtext("a:title", "", ns) or "").split())
        abstrakt = " ".join((e.findtext("a:summary", "", ns) or "").split())
        data = (e.findtext("a:published", "", ns) or "")[:10]
        ident = (e.findtext("a:id", "", ns) or "").rsplit("/abs/", 1)[-1]
        if not tytul or data < granica or _ZAKAZANY_TEMAT.search(tytul + " " + abstrakt):
            continue
        out.append({"id": ident, "tytul": tytul, "abstrakt": abstrakt[:1100], "data": data})
    # PAMIEC W TYTULE NAJPIERW (stabilnie, wiec w grupie zostaje kolejnosc od najswiezszej): model
    # widzi szesc pierwszych, a zapytanie przepuszcza tez prace, w ktorych pamiec jest tylko wzmianka.
    out.sort(key=lambda p: "memory" not in p["tytul"].lower())
    return out


# --------------------------------------------------------------------------- wybor i karta

def _pkt(x: float) -> str:
    return "%+.1f" % (x * 100)


def wybierz_wynik(tabela: list[dict[str, Any]], stan: dict[str, Any]) -> tuple[dict[str, Any] | None, str]:
    """Ktory wynik niesie notke: najpierw program NOWY od ostatniej promocji, potem jeszcze nie promowany.

    Glowny wynik to zawsze wiersz z wygrana (`practical`/`positive`) — nierozstrzygniety albo
    rownowazny moze stac w notce tylko jako kontrola obok, nigdy jako „dziala".
    """
    widziane = set(stan.get("widziane_programy") or [])
    promowane = [p.get("program") for p in (stan.get("promowane") or [])]
    wygrane = [w for w in tabela if w["stan"] in STANY_WYGRANEJ]
    nowe = [w for w in wygrane if w["program"] not in widziane]
    if nowe and widziane:            # pierwsze uruchomienie: wszystko „nowe", wiec nie ma czego oglaszac
        return nowe[0], "NOWY_WYNIK"
    for w in wygrane:
        if w["program"] not in promowane:
            return w, "Z_TABELI"
    if wygrane:                      # wszystko juz bylo: najdawniej promowany
        kolejnosc = {p: i for i, p in enumerate(promowane)}
        return min(wygrane, key=lambda w: kolejnosc.get(w["program"], -1)), "Z_TABELI"
    return None, ""


def karta(wynik: dict[str, Any], tabela: list[dict[str, Any]], rodzaj: str,
          commity: list[str], tekst_pakietu: str) -> str:
    """Fakty, z ktorych wolno pisac. Liczby w punktach procentowych sa tu policzone KODEM."""
    lin = ["MAIN RESULT (%s) — program %s, %s units, measure: %s" % (
        "first published since our last note" if rodzaj == "NOWY_WYNIK" else "from our published results table",
        wynik["program"], wynik["jednostki"], wynik["miara"]),
        "  %s: %s percentage points (95%% interval %s to %s), state: %s" % (
            wynik["porownanie"], _pkt(wynik["roznica"]), _pkt(wynik["przedzial"][0]),
            _pkt(wynik["przedzial"][1]), wynik["stan"])]
    reszta = [w for w in tabela if w["program"] == wynik["program"] and w is not wynik]
    for w in reszta:
        lin.append("  %s: %s percentage points (95%% interval %s to %s), state: %s%s" % (
            w["porownanie"], _pkt(w["roznica"]), _pkt(w["przedzial"][0]), _pkt(w["przedzial"][1]),
            w["stan"], "" if w["stan"] in STANY_WYGRANEJ else " — NOT an effect; may only appear as the control that did nothing / is unresolved"))
    lin.append("All published programs: %d comparisons across %d programs." % (
        len(tabela), len({w["program"] for w in tabela})))
    if commity:
        lin.append("\nWHAT CHANGED IN THE REPO SINCE OUR LAST NOTE (commit titles):")
        lin += ["  - " + c for c in commity[:12]]
    if tekst_pakietu:
        lin.append("\nTHE PACKAGE README (question, setup, caveats):\n" + tekst_pakietu)
    return "\n".join(lin)


# --------------------------------------------------------------------------- sprawdzenie kodem

def _formy(x: str) -> set[str]:
    """Liczba i jej zaokraglenia (12.4 -> 12.4, 12; 0.250 -> 0.25, 0.250)."""
    x = x.replace(",", ".").replace("−", "-").lstrip("+-")
    out = {x}
    try:
        v = float(x)
    except ValueError:
        return out
    out |= {("%g" % v), ("%.1f" % v), ("%d" % round(v)), ("%.2f" % v), ("%.3f" % v)}
    return out


def liczby_spoza(notka: str, zrodla: str) -> list[str]:
    """Liczby z notki, ktorych nie ma (w zadnej formie) w zrodlach. Pojedyncze cyfry 0-9 i lata wolno."""
    dozwolone: set[str] = set()
    for m in _LICZBA.findall(zrodla):
        dozwolone |= _formy(m)
    zle = []
    for m in _LICZBA.findall(notka):
        czysta = m.replace(",", ".").replace("−", "-").lstrip("+-")
        try:
            v = float(czysta)
        except ValueError:
            continue
        if (v.is_integer() and 0 <= v <= 10) or (v.is_integer() and 1990 <= v <= 2100):
            continue
        if not (_formy(czysta) & dozwolone) and czysta not in dozwolone:
            zle.append(m)
    return zle


def sprawdz_notke(tekst: str, zrodla: str) -> list[str]:
    """Co jest nie tak z notka (pusta lista = mozna wystawic). Zrodla = karta + praca z arXiv."""
    bledy = []
    slow = len(tekst.split())
    if not SLOW_MIN <= slow <= SLOW_MAX:
        bledy.append("length %d words, must be %d-%d" % (slow, SLOW_MIN, SLOW_MAX))
    if not _MY.search(tekst):
        bledy.append("must say plainly it is OUR project (we/our/us)")
    if _ZAKAZANE.search(tekst):
        bledy.append("never 'prove/proof/guarantee' — these are measured results with intervals")
    if _ZAKAZANY_TEMAT.search(tekst):
        bledy.append("must not mention that study")
    if _URL.search(tekst):
        bledy.append("no links or addresses in the text; the code appends the repo link")
    zle = liczby_spoza(tekst, zrodla)
    if zle:
        bledy.append("numbers not in the card: %s" % ", ".join(zle[:6]))
    return bledy


def oczysc(tekst: str) -> str:
    return re.sub(r"[ \t]+\n", "\n", str(tekst or "")).strip()


# --------------------------------------------------------------------------- pisanie

SYSTEM = ("You write one Substack note for a publication that runs an open research repository on "
          "memory for LLM agents. Return JSON only.")


@stages._na_kanal("notka")
def napisz(karta_txt: str, prace: list[dict[str, str]], *, conn: Any, run_id: int | None) -> dict[str, Any]:
    """Jedno wywolanie modelu (+ jedna poprawka, gdy kod znajdzie bledy). Zwraca {tekst, praca, bledy, model}."""
    import llm

    prace_txt = "\n\n".join("[%d] %s (arXiv %s, %s)\n%s" % (i + 1, p["tytul"], p["id"], p["data"], p["abstrakt"])
                            for i, p in enumerate(prace[:6])) or "(none this time)"
    prompt = stages._prompt("promocja_repo.md", karta=karta_txt, prace=prace_txt)
    bledy: list[str] = []
    tekst, praca = "", None
    for proba in range(2):
        tresc = prompt if not bledy else (
            prompt + "\n\n## Your previous draft failed these checks — fix every one:\n- "
            + "\n- ".join(bledy) + "\n\nPrevious draft:\n" + tekst)
        dane = llm.parse_json(llm.call("promocja_repo", SYSTEM, tresc, conn=conn, run_id=run_id)) or {}
        tekst = oczysc(dane.get("note") or "")
        try:
            nr = int(dane.get("paper") or 0)
        except (TypeError, ValueError):
            nr = 0
        praca = prace[nr - 1] if 1 <= nr <= len(prace[:6]) else None
        zrodla = karta_txt + ("\n" + praca["tytul"] + "\n" + praca["abstrakt"] if praca else "")
        bledy = sprawdz_notke(tekst, zrodla)
        if not bledy:
            break
    return {"tekst": tekst, "praca": praca, "bledy": bledy,
            "model": str(config.MODEL_FOR.get("promocja_repo", ""))}


def z_linkiem(tekst: str) -> str:
    return tekst.rstrip() + "\n\n" + URL_REPO


# --------------------------------------------------------------------------- przebieg

def metryki() -> dict[str, Any]:
    try:
        d = _get(API).json()
        return {"gwiazdki": d.get("stargazers_count"), "forki": d.get("forks_count")}
    except Exception:                                       # noqa: BLE001
        return {}


def przygotuj(teraz: datetime, stan: dict[str, Any]) -> dict[str, Any] | None:
    """Dane i karta na ten tydzien (bez modelu). None, gdy nie ma czego promowac."""
    readme = _get(SUROWE + "README.md").text
    tabela = tabela_wynikow(readme)
    wynik, rodzaj = wybierz_wynik(tabela, stan)
    if not wynik:
        print("  [promocja repo] w tabeli wynikow nie ma zadnej wygranej — nie pisze", flush=True)
        return None
    commity, sha = commity_od(stan.get("ostatni_sha"))
    try:
        prace = prace_arxiv(teraz)
    except Exception as exc:                                # noqa: BLE001 — bez arXiv notka i tak ma o czym byc
        print("  [promocja repo] arXiv nie odpowiedzial (%s) — bez pracy" % type(exc).__name__, flush=True)
        prace = []
    k = karta(wynik, tabela, rodzaj, commity, pakiet(wynik["sciezka"]))
    return {"tabela": tabela, "wynik": wynik, "rodzaj": rodzaj, "commity": commity,
            "sha": sha, "prace": prace, "karta": k}


def po_publikacji(stan: dict[str, Any], dane: dict[str, Any], notka: dict[str, Any],
                  wynik_publikacji: dict[str, Any], teraz: datetime) -> dict[str, Any]:
    """Stan po POTWIERDZONEJ publikacji: tydzien zamkniety, co promowane, co widziane."""
    stan = dict(stan)
    stan["tydzien"] = tydzien(teraz)
    stan["ostatni_sha"] = dane.get("sha") or stan.get("ostatni_sha")
    stan["widziane_programy"] = sorted({w["program"] for w in dane["tabela"]}
                                       | set(stan.get("widziane_programy") or []))
    stan.setdefault("promowane", []).append({
        "program": dane["wynik"]["program"], "porownanie": dane["wynik"]["porownanie"],
        "rodzaj": dane["rodzaj"], "dzien": teraz.strftime("%Y-%m-%d"),
        "id_notki": wynik_publikacji.get("id"),
        "praca": (notka.get("praca") or {}).get("id")})
    stan.setdefault("metryki", []).append({"dzien": teraz.strftime("%Y-%m-%d"), **metryki()})
    return stan


def blok(conn: Any, run_id: int | None, wyslij: bool, *, teraz: datetime | None = None,
         wymus: bool = False) -> dict[str, Any] | None:
    """Wola go `run.py` w kazdym przebiegu dnia. Sam decyduje, czy dzis jest dzien promocji."""
    teraz = teraz or datetime.now(timezone.utc)
    stan = wczytaj_stan()
    ok, powod = nalezna(teraz, stan)
    if not ok and not wymus:
        print("  [promocja repo] nie teraz: %s" % powod, flush=True)
        return None
    dane = przygotuj(teraz, stan)
    if not dane:
        return None
    if wyslij:
        # PROBA LICZY SIE PRZED MODELEM: trzy przebiegi z odrzucona notka i koniec do nastepnego tygodnia.
        t = tydzien(teraz)
        proby = stan.setdefault("proby", {})
        proby[t] = int(proby.get(t, 0)) + 1
        zapisz_stan(stan)
    notka = napisz(dane["karta"], dane["prace"], conn=conn, run_id=run_id)
    w = dane["wynik"]
    print("  [promocja repo] %s: %s %s (%s pkt), praca: %s" % (
        dane["rodzaj"], w["program"], w["porownanie"], _pkt(w["roznica"]),
        (notka["praca"] or {}).get("tytul", "brak")[:70]), flush=True)
    if notka["bledy"]:
        print("  [promocja repo] notka odrzucona przez sprawdzenie: %s" % "; ".join(notka["bledy"]), flush=True)
        for linia in notka["tekst"].splitlines():
            print("  x %s" % linia, flush=True)
        return {"dane": dane, "notka": notka, "wyslane": False}
    tekst = z_linkiem(notka["tekst"])
    if not wyslij:
        print("  --- NA SUCHO, NIE WYSTAWIAM (promocja repo) ---", flush=True)
        for linia in tekst.splitlines():
            print("  | %s" % linia, flush=True)
        return {"dane": dane, "notka": notka, "tekst": tekst, "wyslane": False}
    import browser
    wynik_publikacji = browser.wystaw_notke(
        tekst, wyslij=True, typ="REPO", forma="REPO", model=notka["model"],
        pomiar={"eksperymenty": {"promocja_repo": "on"},
                "repo": {"program": w["program"], "porownanie": w["porownanie"],
                         "rodzaj": dane["rodzaj"], "praca": (notka["praca"] or {}).get("id")}})
    if wynik_publikacji.get("wyslane"):
        zapisz_stan(po_publikacji(wczytaj_stan(), dane, notka, wynik_publikacji, teraz))
        print("  [promocja repo] wystawiona, id %s" % wynik_publikacji.get("id"), flush=True)
    return {"dane": dane, "notka": notka, "tekst": tekst, "wyslane": bool(wynik_publikacji.get("wyslane"))}


def main() -> int:
    import db
    wymus = "--wymus" in sys.argv
    conn = db.connect()
    blok(conn, None, wyslij=False, wymus=wymus)
    return 0


if __name__ == "__main__":
    sys.exit(main())
