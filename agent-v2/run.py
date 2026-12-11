"""Jedno polecenie uruchamiające — to samo lokalnie i na serwerze.

    python agent-v2/run.py
    python agent-v2/run.py --stop-after scout
    python agent-v2/run.py --use-cache          # nie płać drugi raz za etap N-1

Bez interaktywnych promptów: na serwerze nie ma komu odpowiedzieć. Logi na
stdout, żeby harmonogram je przechwycił.
"""

from __future__ import annotations

import argparse
import os
import json
import sys
import traceback
from typing import Any, Callable

import config
import db
import gates
import llm
import persona
import seria
import stages

# DWA WYJATKI, KTORE NIE SA AWARIA JEDNEGO WYWOLANIA, TYLKO STANEM KONTA.
#
# `llm.BudgetExceeded` i `llm.PreflightFailed` dziedzicza po `RuntimeError`,
# wiec kazde `except Exception` ponizej lapalo je razem ze zlym JSON-em.
# `PreflightFailed` leci z `KILL_SWITCH=true`, braku klucza API, braku sufitu
# tokenow i odmowy dostawcy; `BudgetExceeded` z sufitu przebiegu (1,60 USD),
# dziennego sufitu toru i miesiecznego.
#
# WADA ZASTANA, NIE REGRES: `git show e88b456 -- agent-v2/run.py` nie tknal
# zadnej z czterech oslon ponizej. Ale ekspozycja byla ta sama, co w
# `artykul_z_puli.py`: sciezka `--wyslij` prowadzi przez `save`, `grafika`
# i `zweryfikuj` prosto do `browser.wystaw_artykul(path, wyslij=True)`, a
# `stages.zweryfikuj` na tym samym bledzie budzetu oddawalo `safe_to_post:
# True`. Cztery polkniete bramki plus przepuszczajaca piata to publikacja
# bez ani jednej dzialajacej kontroli.
#
# Krotka jest DOKLADNIE ta sama, co w `artykul_z_puli.PRZERYWAJA`
# i `stages.PRZERYWAJA` — trzy pliki maja mowic to samo. Bierzemy klasy
# z `llm`, a nie ze `stages`, bo testy podmieniaja `stages` na atrape.
#
# `llm.Truncated` NIE jest tu wymieniony celowo: odpowiedz ucieta na suficie
# tokenow to awaria JEDNEGO wywolania, po ktorej budzet nadal istnieje —
# i to wlasnie ona ma prawo isc dalej z wartoscia zapasowa.
PRZERYWAJA = (llm.BudgetExceeded, llm.PreflightFailed)

STAGES = (
    "scout", "feasibility", "discovery", "fetch",
    "classify", "synthesis", "warto_pisac", "write", "review", "forma",
)

CACHE_DIR = config.DATA_DIR / "cache"


def _utf8_stdout() -> None:
    """Konsola Windows domyślnie cp1252 i wywala się na polskich znakach.

    Serwer ma UTF-8, więc bez tego błąd wychodzi wyłącznie na jednym z tych
    dwóch komputerów — czyli najgorszy możliwy rodzaj błędu.
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def cached(stage: str, produce: Callable[[], Any], use_cache: bool) -> Any:
    """Zapisuje wynik etapu i oddaje go z dysku zamiast płacić drugi raz.

    Zasada z briefu: testując etap N, użyj zapisanego wyniku etapu N-1.
    """
    path = CACHE_DIR / f"{stage}.json"
    if use_cache and path.exists():
        print(f"  [{stage}] z pamięci podręcznej — bez opłaty", flush=True)
        return json.loads(path.read_text(encoding="utf-8"))
    value = produce()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    return value


class JuzDziala(RuntimeError):
    pass


ZNACZNIK_KOPII_TESTOWEJ = config.AGENT_DIR / "TO_JEST_KOPIA_TESTOWA"


def odmow_publikacji_z_kopii(wyslij: bool) -> None:
    """Kopia testowa nie ma prawa nic opublikowac. Nigdy.

    Wlasciciel: „nie odpalaj go na produkcji, wersja v2 ma byc jako test".
    Sama dyscyplina nie wystarczy — wystarczy raz dopisac `--wyslij` z pamieci
    miesnowej i eksperyment wyjdzie na zywe konto, czego nie da sie cofnac.
    Wiec kopia testowa nosi plik-znacznik obok `config.py`, a ten plik odbiera
    jej prawo publikowania. Produkcja znacznika nie ma i dziala normalnie.
    """
    if wyslij and ZNACZNIK_KOPII_TESTOWEJ.exists():
        raise SystemExit(
            "ODMOWA: to jest kopia testowa (%s), a --wyslij publikuje NA ZYWO. "
            "Produkcja stoi w ~/nothing-is-accidental-agent na galezi main. "
            "Jesli naprawde chcesz publikowac stad, usun ten plik swiadomie."
            % ZNACZNIK_KOPII_TESTOWEJ
        )


def zajmij_zamek():
    """Nie pozwala dwóm przebiegom działać naraz.

    Na serwerze harmonogram odpali agenta o stałej godzinie niezależnie od tego,
    czy poprzedni przebieg się skończył. Dwa procesy naraz to dwa razy ten sam
    artykuł i dwa razy ta sama notka — a tego nie da się cofnąć. To nie jest
    kwestia „czy", tylko „kiedy", więc zamek jest przed pierwszym uruchomieniem
    z harmonogramu, nie po pierwszej wpadce.

    Zamek trzyma system plików, nie my: przy zabiciu procesu blokada znika sama,
    więc nie zostawia po sobie zakleszczenia, które trzeba by odblokowywać ręcznie.
    """
    sciezka = config.DATA_DIR / "agent.lock"
    sciezka.parent.mkdir(parents=True, exist_ok=True)
    uchwyt = open(sciezka, "w", encoding="utf-8")
    try:
        try:                      # Linux, czyli serwer
            import fcntl
            fcntl.flock(uchwyt, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except ImportError:       # Windows, czyli komputer właściciela
            import msvcrt
            msvcrt.locking(uchwyt.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        uchwyt.close()
        raise JuzDziala(
            f"Inny przebieg już działa (zamek: {sciezka}). Kończę bez zmian."
        ) from None
    uchwyt.write(f"{os.getpid()}\n")
    uchwyt.flush()
    return uchwyt


def opis_celu(cel: dict) -> dict:
    """Co wiedzielismy o celu w chwili pisania — do dziennika.

    Te liczby juz mamy w reku przy wyborze celu i dotad je wyrzucalismy. Bez nich
    przeglad po kilku dniach mowi tylko „napisano osiemnascie komentarzy", a nie
    umie odpowiedziec na jedyne pytanie, ktore cos zmienia: czy komentarz jako
    piaty wraca czesciej niz jako piecdziesiaty i ktore hasla przynosza rozmowy.
    """
    import kanal

    return {
        "publikacja": (cel.get("pub") or "")[:80],
        # POLE `komu` TAK SAMO JAK PRZY POLUBIENIACH — uchwyt, nie nazwa.
        #
        # Dotad komentarz zapisywal wylacznie `publikacja` („Naval"), a
        # polubienie `komu` („genieai"). Dwa kanaly mowily o tych samych
        # ludziach dwoma jezykami i nie dalo sie ich zestawic. Zmierzone
        # 3 wrzesnia 2026: `komu` przy komentarzach 0 ze 149 wpisow, przy
        # polubieniach 23 z 23 od 1 wrzesnia.
        #
        # `publikacja` ZOSTAJE — nazwa jest do czytania w przegladzie, uchwyt
        # do laczenia. Wpisanie nazwy pod `komu` dalo by pole wygladajace na
        # laczalne i nie bedace nim, czyli wade gorsza od braku pola.
        "komu": (cel.get("uchwyt") or "")[:60],
        "skad": (cel.get("skad") or "")[:60],
        # Ilu bylo przed nami. To jest ta liczba, o ktora chodzi najbardziej.
        "komentarzy_przed": int(cel.get("komentarze") or 0),
        "reakcje_celu": int(cel.get("reakcje") or 0),
        "wiek_celu_min": round(kanal._wiek_minut(cel.get("data", "")), 1),
    }


class _BezLimituAutorow:
    """Limit u autora, gdy `kanal` go nie ma — atrapa w testach `dzien()`. Nic nie ogranicza."""

    def wolno(self, x: dict) -> bool:
        return True

    def zapisz(self, x: dict) -> None:
        pass

    def odsiej(self, cele: list) -> list:
        return list(cele)


def _limit_autorow(kanal: Any) -> Any:
    """`kanal.LimitAutorow` z dziennika — albo limit pusty, gdy atrapa go nie ma (jak `_ramie`)."""
    klasa = getattr(kanal, "LimitAutorow", None)
    return klasa.z_dziennika() if klasa is not None else _BezLimituAutorow()


def _sito_celow(kanal: Any, cele: list, limit: Any, notki: bool) -> list:
    """`kanal.odsiej_cele` — atrapa bez tej funkcji znaczy „bez sita"."""
    f = getattr(kanal, "odsiej_cele", None)
    return f(cele, limit, notki) if callable(f) else cele


def _zywe_najpierw(kanal: Any, cele: list) -> list:
    """`kanal.zywe_najpierw` — atrapa bez tej funkcji zostawia kolejnosc."""
    f = getattr(kanal, "zywe_najpierw", None)
    return f(cele) if callable(f) else cele


def _wedlug_odpowiadalnosci(kanal: Any, cele: list, notki: bool) -> list:
    """`kanal.wedlug_odpowiadalnosci` — atrapa bez tej funkcji zostawia kolejnosc (i nie dotyka sieci)."""
    f = getattr(kanal, "wedlug_odpowiadalnosci", None)
    return f(cele, notki) if callable(f) else cele


def _persona_pomija(tekst: Any, *, rodzaj: str, conn: Any = None, run_id: Any = None) -> bool:
    """FILTR WEJSCIA PERSONY (`persona.pomin_cel`): True, gdy komentarz skierowany DO NAS pyta wprost o nature konta (bot/AI/czlowiek/eksperyment)
    albo prosi o spotkanie, telefon lub zdjecie. Takiego celu nie czytamy dalej i nie odpowiadamy na niego wcale (decyzja wlasciciela 2.11);
    log persony zapisuje tylko kategorie i dlugosc, bez tresci. Flaga `PERSONA` wylaczona = zawsze False."""
    if not getattr(config, "PERSONA", False):
        return False
    try:
        powod = persona.pomin_cel(str(tekst or ""), do_nas=True)
        # v1 (13.11.2026): gdy wzorce milcza, rozstrzyga klasyfikator (fail-closed, `persona.natura_klasyfikator`).
        if not powod and conn is not None:
            with db.kanal("odpowiedz"):
                powod = persona.natura_klasyfikator(conn, run_id, str(tekst or ""))
    except Exception:                                        # noqa: BLE001 — siatka nie moze zatrzymac przebiegu
        return False
    if powod:
        persona.dziennik("cel_pominiety", rodzaj=rodzaj, powod=powod, znakow=len(str(tekst or "")))
        print(f"  [persona] pomijam cel ({powod}): bez odpowiedzi", flush=True)
    return bool(powod)


def _ramie_stale(nazwa: str, miejsce: Any, dzien: str | None = None) -> str:
    """`stages.ramie_stale` (bez daty w losowaniu) — a atrapa `stages` bez niej schodzi do zwyklego `_ramie`."""
    f = getattr(stages, "ramie_stale", None)
    return f(nazwa, miejsce, dzien) if callable(f) else _ramie(nazwa, miejsce, dzien)


def _ramie(nazwa: str, miejsce: Any, dzien: str | None = None) -> str:
    """Ramie eksperymentu z `stages.ramie` — a atrapa `stages` bez tej funkcji
    znaczy „eksperyment nie trwa".

    Testy `dzien()` podstawiaja okrojony modul `stages` (tylko to, czego dany
    test potrzebuje). Bez tej furtki kazdy z nich zalezalby od kalendarza: od
    29.09.2026 E14 dzieli miejsca na komentarze losowo, wiec test komentarzy pod
    artykulami dostawalby w jedne dni cel, a w inne nie.
    """
    f = getattr(stages, "ramie", None)
    return f(nazwa, miejsce, dzien) if callable(f) else ""


def przydzial_komentarzy(n: int, klucz: Any = "", dzien: str | None = None) -> dict[str, Any]:
    """Ile miejsc na komentarz dostaje blok pod ARTYKULAMI, a ile pod NOTKAMI.

    Bez eksperymentu jak dotad: artykuly `n`, notki `max(1, n // 2)` (patrz
    `dyskusje`). E14 (`config.EKSPERYMENTY["cel_komentarza"]`, decyzja wlasciciela
    28.09.2026): TA SAMA liczba miejsc, ale kazde losuje rodzaj celu — „on" pod
    notka, „off" pod artykulem. W E14 miejsce, ktorego blok nie zapelni, przepada;
    nie przechodzi do drugiego bloku, bo wtedy rodzaj celu zalezalby od tego,
    gdzie akurat byly cele. `klucz` = numer przebiegu: ten sam przebieg zawsze da
    ten sam podzial.

    POZA E14 (od 20.10.2026) wolne miejsca pod artykulami ida pod notki —
    `nadwyzka_pod_notkami` w `dzien()`, regula zapisana przed ocena 13.10.
    """
    if n <= 0:
        return {"artykuly": 0, "notki": 0, "e14": False}
    razem = n + max(1, n // 2)
    ramiona = [_ramie("cel_komentarza", "%s-%d" % (klucz, i), dzien)
               for i in range(razem)]
    if not all(ramiona):
        # ODWROCONE 16.11.2026 (analiza przyrostu): pod artykulami 0 zapisow na 247 komentarzy i 0 odwiedzin
        # profilu od 19.10, pod notkami 13 zapisow na 482 (2,7 na 100). Ta sama suma miejsc, wieksza czesc
        # pod notkami; wolne miejsca spod artykulow nadal ida pod notki (`nadwyzka_pod_notkami`).
        return {"artykuly": max(1, n // 2), "notki": n, "e14": False}
    notki = sum(1 for r in ramiona if r == "on")
    return {"artykuly": razem - notki, "notki": notki, "e14": True}


def uloz_wedlug_swiezosci(cele: list[dict], klucz: Any = "",
                          dzien: str | None = None) -> list[dict]:
    """E15 (`swiezosc_celu`): kolejnosc celow, kazdy z ramieniem w polu `_e15`.

    Miejsce z ramieniem „on" bierze NAJSWIEZSZY z pozostalych celow mlodszy niz
    `config.SWIEZY_CEL_MIN` minut, jesli taki jest; „off" — nastepny w kolejnosci
    wyboru. Nie obchodzi progu `kanal._za_swiezy` (1,5-15 h dla artykulu, 20-90 min
    dla notki): swiezy cel to ten, ktory PRZESZEDL ten prog — wiec pod artykulami
    ramie zwykle nie ma czego wziac. Poza eksperymentem lista bez zmian.
    """
    import kanal

    if not cele or not _ramie("swiezosc_celu", "%s-0" % klucz, dzien):
        return cele
    pozostale, out = list(cele), []
    while pozostale:
        r = _ramie("swiezosc_celu", "%s-%d" % (klucz, len(out)), dzien)
        nr = 0
        if r == "on":
            wieki = [kanal._wiek_minut(c.get("data", "")) for c in pozostale]
            swieze = [i for i, w in enumerate(wieki) if w < config.SWIEZY_CEL_MIN]
            if swieze:
                nr = min(swieze, key=lambda i: wieki[i])
        out.append({**pozostale.pop(nr), "_e15": r})
    return out


def notki_w_porze(ile: int, zostalo_przebiegow: int, dzien: str | None = None) -> int:
    """Ile notek wolno w TYM przebiegu wedlug pory doby — E16 (`pora_notki`).

    Trzy notki na dobe przy pieciu przebiegach wychodza dzis w pierwszych
    trzech (7:20, 13:00 i 15:20 ET). W dniu „on" przebiegi przed
    `config.PORA_NOTKI_OD_PRZEBIEGU` notek nie wystawiaja, wiec reszta dzieli sie
    na pozostale (15:20, 17:30 i 19:40 ET). Numer przebiegu z tego samego
    licznika co podzial normy (`ile_przebiegow_zostalo`). Dzien „off" i czas
    poza eksperymentem — bez zmian.
    """
    nr = config.PRZEBIEGOW_DZIENNIE - zostalo_przebiegow + 1
    if (ile and nr < config.PORA_NOTKI_OD_PRZEBIEGU
            and _ramie("pora_notki", 0, dzien) == "on"):
        return 0
    return ile


def pamiec_do_celu(uchwyt: Any, klucz: Any, dzien: str | None = None) -> dict[str, Any]:
    """E21: pamiec rozmowcy dla tego celu i ramie eksperymentu `pamiec_rozmowcy`.

    Oddaje {"tekst": blok do promptu albo "", "ramie", "wymian", "znaki"}. Ramie
    dostaje TYLKO rozmowa z kims, z kim byl juz kontakt — tylko tam pamiec moze
    cos zmienic, wiec tylko tam porownanie cos mowi. Awaria pamieci nie zatrzymuje
    komentarza: piszemy bez niej, jak dotad. Atrapa `stages` bez tej funkcji
    (testy `dzien()`) = pamieci nie ma, jak przy `_ramie`.
    """
    pusto = {"tekst": "", "ramie": "", "wymian": 0, "znaki": 0}
    f = getattr(stages, "pamiec_rozmowcy", None)
    if not callable(f) or not uchwyt:
        return pusto
    try:
        pam = f(uchwyt)
    except Exception as exc:
        print("  [pamiec] nie zbudowalem (%s) — pisze bez niej" % type(exc).__name__,
              flush=True)
        return pusto
    if not (pam or {}).get("wymian"):
        return pusto
    r = _ramie("pamiec_rozmowcy", klucz, dzien)
    tekst = pam.get("tekst", "") if r == "on" else ""
    if r:
        print("  [pamiec] E21 %s — wczesniejszych rozmow z ta osoba: %d%s"
              % (r, pam["wymian"], (", %d znakow w prompcie" % len(tekst)) if tekst else ""),
              flush=True)
    return {"tekst": tekst, "ramie": r, "wymian": int(pam["wymian"]), "znaki": len(tekst)}


def pola_pamieci(e21: dict | None) -> dict[str, Any]:
    """Pola dziennika E21: ile wczesniejszych rozmow i ile znakow pamieci poszlo.

    ZERO TEZ SIE ZAPISUJE: `pamiec_wymian: 0` znaczy „sprawdzone, kontaktu nie
    bylo", a brak pola — „wpis sprzed E21". Bez tego monitoring nie odroznilby
    rozmowy z obcym od pamieci, ktora w ogole nie ruszyla (`alarm.pamiec_rozmowcow`).
    """
    if e21 is None:
        return {}
    return {"pamiec_wymian": int(e21.get("wymian") or 0),
            "pamiec_znaki": int(e21.get("znaki") or 0)}


def ramiona_komentarza(cel: dict, pod: str, e14: bool) -> dict[str, Any]:
    """Pola dziennika komentarza: rodzaj celu, ramiona E14/E15/E21, pamiec (E21)."""
    ekspe = {}
    if e14:
        ekspe["cel_komentarza"] = "on" if pod == "notka" else "off"
    if cel.get("_e15"):
        ekspe["swiezosc_celu"] = cel["_e15"]
    # Cel bez `_e21` (pamieci nie liczono) nie dostaje pol pamieci — brak pola
    # ma znaczyc „nie sprawdzano", a nie „bez kontaktu" (`pola_pamieci`).
    e21 = cel.get("_e21")
    if (e21 or {}).get("ramie"):
        ekspe["pamiec_rozmowcy"] = e21["ramie"]
    # E23 — MANIERA KOMENTARZA: ramie w `eksperymenty`, reszta (pytanie, wpisy historii, pamiec rozmowcy
    # wymuszona w ramieniu „on") jako pola obok, tylko gdy cel je ma.
    if cel.get("_maniera"):
        ekspe["maniera_komentarza"] = cel["_maniera"]
    return {"pod": pod, **pola_pamieci(e21), **pola_maniery(cel), **pola_odpowiadalnosci(cel),
            **({"eksperymenty": ekspe} if ekspe else {})}


def pola_maniery(cel: dict) -> dict[str, Any]:
    """Pola dziennika E23 poza ramieniem: pytanie na koncu (tak/nie), ile wpisow historii, pamiec rozmowcy."""
    out: dict[str, Any] = {}
    if "_maniera_pytanie" in cel:
        out["maniera_pytanie"] = bool(cel["_maniera_pytanie"])
    if "_historia_n" in cel:
        out["historia_n"] = int(cel["_historia_n"] or 0)
    if cel.get("_pamiec_b"):
        out["pamiec_b_wymian"] = int(cel["_pamiec_b"])
    if cel.get("_historia_blad"):
        out["historia_blad"] = True          # awaria budowy historii ≠ brak powiazanych wpisow (historia_n = 0)
    # Oceny tekstu, ktory FAKTYCZNIE wyszedl (oba ramiona): zasady stylu i podloga wymyslonego przezycia. Dzieki nim
    # test manipulacji E23 i stop bezpieczenstwa liczy sie z dziennika, nie z logu konsoli.
    if cel.get("_zasady_stylu"):
        out["zasady_stylu"] = [str(x) for x in cel["_zasady_stylu"]]
    if cel.get("_podloga"):
        out["podloga"] = str(cel["_podloga"])[:80]
    return out


def zapisz_cisze(cel: dict, pod: str, out: dict, e14: bool) -> None:
    """Slad celu, pod ktorym NIE powstal komentarz (cisza modelu albo zapora) — z ramieniem E23.

    Bez tego ocena z dziennika to analiza tylko tych celow, z ktorych komentarz wyszedl, a ramiona moga rozni sie
    czestoscia ciszy (prompt B ma ostrzejsza regule „bez wymyslania wady"). Osobny plik, nie dziennik: nowy
    `rodzaj` w dzienniku moglby zmienic liczniki innych modulow. Awaria zapisu nie zatrzymuje przebiegu.
    """
    try:
        from datetime import datetime, timezone
        kand = out.get("candidates") or []
        wpis = {"kiedy": datetime.now(timezone.utc).isoformat(), "pod": pod,
                "gdzie": str(cel.get("url") or cel.get("id") or "")[:200],
                "kandydatow": len(kand), "cisza": sum(1 for k in kand if not k.get("comment")),
                "zapora": sum(1 for k in kand if k.get("comment") and not k.get("safe_to_post")),
                "powody": [str(k.get("reason_if_silent") or "")[:40] for k in kand if not k.get("comment")],
                **ramiona_komentarza(cel, pod, e14)}
        with (config.DATA_DIR / "cele_bez_komentarza.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(wpis, ensure_ascii=True) + chr(10))
    except Exception:                   # noqa: BLE001
        pass


def pola_odpowiadalnosci(cel: dict) -> dict[str, Any]:
    """Pola dziennika: jak bardzo autor odpowiadal komentujacym, gdy wybieralismy cel (`odpowiadalnosc.py`)."""
    try:
        import odpowiadalnosc
        return odpowiadalnosc.pola_dziennika(cel)
    except Exception:                   # noqa: BLE001 — pole pomocnicze, nie wolno zatrzymac zapisu komentarza
        return {}


def dane_maniery(cel: dict, tekst_celu: str, dzien: str | None = None, *, run_id: int | None = None,
                 zadanie: str = "komentarz", wyslij: bool | None = None) -> dict[str, Any]:
    """E23 (`maniera_komentarza`): ramie celu i to, co ramie „on" dopisuje do wywolania `comment_on`.

    Ramie losuje `stages.ramie` po adresie celu (1:1, stale dla celu). Zapisuje je w `cel["_maniera"]`
    (stad `ramiona_komentarza` bierze je do dziennika). W ramieniu „off" i poza eksperymentem oddaje {} —
    `comment_on` pisze wtedy dokladnie jak dotad. W ramieniu „on" oddaje:
      - `maniera`: "on" (wybiera `komentarz_b.md`),
      - `pytanie`: czy TEN komentarz ma sie konczyc pytaniem (czestosc ustala kod, `MANIERA_PYTANIE_UDZIAL`),
      - `historia`: blok „co to konto juz mowilo" z wlasnego dziennika (`historia_konta.blok`),
      - `pamiec`: pamiec rozmowcy, gdy E21 jej nie dala (E21 skonczyl sie 27.10; ramie „on" ma ja zawsze).
    Awaria historii lub pamieci nie zatrzymuje komentarza: piszemy bez niej.
    """
    klucz = cel.get("url") or cel.get("id") or ""
    r = _ramie_stale("maniera_komentarza", klucz, dzien)
    cel["_maniera"] = r
    # N1 — CIEN PAMIECI (`pamiec_cien`): zapis, co wstrzyknelaby surowa pamiec wlasnej historii dla tego komentarza.
    # NIE zmienia niczego, co dostaje model ani co zwraca ta funkcja; fail-open; wylacznik `config.PAMIEC_CIEN`.
    try:
        import pamiec_cien
        pamiec_cien.cien_komentarza(tekst_celu, str(klucz), r, zadanie=zadanie, run_id=run_id,
                                    autor=str(cel.get("uchwyt") or ""), wyslij=wyslij, katalog=config.DATA_DIR)
    except Exception as exc:            # noqa: BLE001 — cien nie moze zatrzymac komentarza, ale awaria ma zostawic slad w logu
        try:
            print("  [cien] nie zapisalem (%s)" % type(exc).__name__, flush=True)
        except Exception:               # noqa: BLE001
            pass
    if r != "on":
        if r == "off":
            print("  [maniera] E23 off", flush=True)
        return {}
    out: dict[str, Any] = {"maniera": "on"}
    los = getattr(stages, "los_stale", None)
    cel["_maniera_pytanie"] = bool(callable(los) and los("maniera_pytanie", klucz) < config.MANIERA_PYTANIE_UDZIAL)
    out["pytanie"] = cel["_maniera_pytanie"]
    try:
        import historia_konta
        blok, n = historia_konta.blok(tekst_celu)
    except Exception as exc:            # noqa: BLE001
        print("  [historia] nie zbudowalem (%s) — pisze bez niej" % type(exc).__name__, flush=True)
        blok, n = "", 0
        cel["_historia_blad"] = True
    if not cel.get("_historia_blad"):
        cel["_historia_n"] = n
    if blok:
        out["historia"] = blok
    if not (cel.get("_e21") or {}).get("tekst") and cel.get("uchwyt"):
        f = getattr(stages, "pamiec_rozmowcy", None)
        if callable(f):
            try:
                pam = f(cel["uchwyt"]) or {}
            except Exception as exc:    # noqa: BLE001
                print("  [pamiec] nie zbudowalem (%s) — pisze bez niej" % type(exc).__name__, flush=True)
                pam = {}
            if pam.get("tekst"):
                out["pamiec"] = pam["tekst"]
                cel["_pamiec_b"] = int(pam.get("wymian") or 0)
    print("  [maniera] E23 on — pytanie na koncu: %s, wpisow historii: %s%s"
          % ("tak" if cel["_maniera_pytanie"] else "nie", "BLAD" if cel.get("_historia_blad") else n,
             (", pamiec rozmowcy: %d" % cel["_pamiec_b"]) if cel.get("_pamiec_b") else ""), flush=True)
    return out


def ramiona_odpowiedzi(c: dict, e21: dict | None) -> dict[str, Any]:
    """Pola dziennika odpowiedzi: uchwyt rozmowcy i E21.

    UCHWYT, BO DOTAD GO NIE BYLO: 60 odpowiedzi z 30 dni i przy zadnej nie wiadomo,
    komu odpisalismy (29.09.2026) — ani pamiec, ani pomiar nie mialy jak ich
    polaczyc z osoba. `komu` przy odpowiedzi pod artykulem jest juz zajete nazwa
    wyswietlana, wiec uchwyt ma wlasne pole.
    """
    out: dict[str, Any] = {}
    if c.get("uchwyt"):
        out["uchwyt"] = str(c["uchwyt"])[:60]
    out.update(pola_pamieci(e21))
    if (e21 or {}).get("ramie"):
        out["eksperymenty"] = {"pamiec_rozmowcy": e21["ramie"]}
    return out


def odpowiedz_zablokowana(c: dict) -> bool:
    """Czy odpowiedz pod artykulem na ten komentarz juz `MAKS_NIEUDANYCH_...` razy nie wyszla.

    Liczy tylko porazki obecnej metody (`browser.METODA_ODPOWIEDZI_POD_ARTYKULEM`).
    Odpowiedzi pod WLASNYMI notkami nie dotyczy. Od 31.10.2026 dotyczy tez
    odpowiedzi `komentarz_obcy` (na nasze komentarze u obcych, w tym pod cudzymi
    notkami): ich sciezka z `note_reply` nie byla uzyta na produkcji, wiec ma
    ten sam wylacznik — po dwoch porazkach nie wraca, bez modelu i bez przerwy.
    """
    import browser   # jak w reszcie modulu: przegladarka dopiero, gdy potrzebna

    if c.get("gdzie") == "komentarz_obcy":
        w_watku = getattr(browser, "nieudane_odpowiedzi_w_watku", None)
        if not callable(w_watku):
            return False
        ile_w_watku = w_watku(c.get("pod_id"))
        if ile_w_watku < config.MAKS_NIEUDANYCH_ODPOWIEDZI_POD_ARTYKULEM:
            return False
        print("  (odpowiedz do %s w cudzym watku: %d nieudane proby — nie probuje"
              " dalej, bez modelu i bez przerwy)"
              % (c.get("autor") or "?", ile_w_watku), flush=True)
        return True
    if c.get("gdzie") != "artykul":
        return False

    f = getattr(browser, "nieudane_odpowiedzi_pod_artykulem", None)
    if not callable(f):
        return False
    ile = f(c.get("id"), c.get("url") or "", c.get("autor") or "")
    if ile < config.MAKS_NIEUDANYCH_ODPOWIEDZI_POD_ARTYKULEM:
        return False
    print("  (odpowiedz pod artykulem %r do %s: %d nieudane proby — nie probuje"
          " dalej, bez modelu i bez przerwy)"
          % (str(c.get("pod_czym") or "")[:34], c.get("autor") or "?", ile), flush=True)
    return True


def bez_powtorzonych_odpowiedzi(czekaja: list[dict]) -> list[dict]:
    """Ta sama cudza odpowiedz moze przyjsc DWIEMA drogami — zostaje pierwsza.

    Trzy zrodla odpowiedzi (pod naszymi notkami, pod naszymi artykulami i pod
    naszymi komentarzami u obcych) nakladaja sie w jednym miejscu: odpowiedz na
    NASZA odpowiedz pod NASZA notka widzi i `nieodpowiedziane` (jako ostatni
    glos w galezi), i `odpowiedzi_na_nasze_komentarze` (jako `note_reply`). Bez
    odsiewu dostalaby dwie odpowiedzi, kazda z wywolaniem modelu. Klucz to numer
    ICH odpowiedzi (`id`); pierwsza zostaje, a kolejnosc zrodel mowi, ktora to:
    wlasne notki sa pierwsze. Pozycje bez numeru nie maja po czym sie powtarzac
    i przechodza bez zmian.
    """
    widziane: set[str] = set()
    wynik: list[dict] = []
    for c in czekaja:
        numer = c.get("id")
        if numer is not None:
            if str(numer) in widziane:
                continue
            widziane.add(str(numer))
        wynik.append(c)
    return wynik


_KONIEC_CZASU: float | None = None


def zostal_czas(na_co: str = "", potrzeba_s: float = 0.0) -> bool:
    """Czy zdazymy jeszcze cokolwiek zrobic przed koncem czasu przebiegu.

    Systemd tnie przebieg po `TimeoutStartSec` i robi to SIGTERM-em w dowolnym
    momencie — takze w polowie wpisywania komentarza. Zdarzylo sie naprawde:
    przebieg z szesnastoma komentarzami do wystawienia zostal ubity po 2,5 h.
    Lepiej skonczyc dzien krocej niz zostac przerwanym w srodku dzialania,
    ktorego nie da sie cofnac.
    """
    import time

    if _KONIEC_CZASU is None:
        return True
    zostalo = _KONIEC_CZASU - time.time()
    if zostalo > potrzeba_s:
        return True
    if potrzeba_s:
        print(f"  czas przebiegu wyczerpany — odpuszczam {na_co or 'reszte'}"
              f" (przerwa {potrzeba_s / 60:.0f} min nie zmiesci sie"
              f" w {max(0.0, zostalo) / 60:.0f} min; dokoncze w nastepnym"
              f" przebiegu)", flush=True)
    else:
        print(f"  czas przebiegu wyczerpany — odpuszczam {na_co or 'reszte'}"
              f" (dokoncze w nastepnym przebiegu)", flush=True)
    return False


# HAMULEC LICZY SIE PER BLOK, NIE PER RODZAJ DZIALANIA.
#
# `browser._POD_RZAD_ZLE` jest slownikiem po RODZAJU i globalnym dla procesu, a
# zerowanym wylacznie powodzeniem. Tymczasem `rytm("komentarz", ...)` wola nie
# tylko blok komentarzy, ale takze dyskusje pod cudzymi notkami, obserwowanie
# i subskrypcje — cztery bloki na jednym liczniku. Trzy nieudane komentarze pod
# rzad konczyly wiec blok komentarzy i NATYCHMIAST po nim trzy nastepne, ktore
# nie wykonaly ani jednej proby. Obserwowanie i subskrypcje wrecz nie moga tego
# licznika podniesc (zapisuja sie jako `obserwacja`/`subskrypcja`), tylko go
# czytaja — dziedziczyly cudza porazke i konczyly sie w milczeniu, bo `rytm`
# zwracalo False jeszcze przed pierwszym klknieciem.
#
# ILE TO KOSZTOWALO. Wg pomiaru z `browser.wystaw_odpowiedz` (siedem dni:
# 29 wpisow `odpowiedz`, z czego 23 to komentarze pod cudzymi notkami) blok
# dyskusji daje WIEKSZOSC wypowiedzi agenta — i to on gasl jako pierwszy po
# bloku komentarzy. Nowe klasy porazek z 1 wrzesnia (brak pola, brak przycisku,
# wyjatek) trafiaja teraz do dziennika, wiec ten licznik zapala sie czesciej
# niz dotad i wada z cichej robi sie codzienna.
#
# ILE KOSZTUJE ZMIANA. Przy naprawde padnietym Substacku kazdy blok wyda teraz
# do 3 wlasnych prob, zanim sie wycofa, zamiast dziedziczyc cudze. Platne sa
# tylko dwa z czterech blokow (komentarze i dyskusje pisza tekst modelem;
# obserwowanie i subskrypcje to samo klikanie), a ocena jednego celu kosztuje
# okolo 2,3 centa — czyli najgorszy przypadek to 3 dodatkowe proby, ~0,07 USD
# na przebieg. Za to blok, ktory dziala, nie ginie przez blok, ktory nie
# dziala.
#
# PROG ZOSTAJE TEN SAM: 2 pod rzad podwajaja przerwe, 3 koncza blok. Zmieniam
# ZASIEG, nie liczbe — hamulec ma sens i chroni przed dobijaniem sie do
# padnietego Substacka, tylko ma to robic tam, gdzie naprawde sie psuje.
_BAZA_HAMULCA: dict[str, int] = {}


def _pod_rzad_w_bloku(co: str, na_co: str) -> int:
    """Ile porazek pod rzad naliczyl TEN blok, odkad sie zaczal.

    Odejmujemy stan licznika z chwili PIERWSZEGO wejscia w blok. Baza zapisuje
    sie wiec zanim blok cokolwiek zrobil — takze wtedy, gdy `rytm` wychodzi
    wczesniej („pierwsze dzialanie w przebiegu nie czeka na nic"). Zapisana
    dopiero przy drugim wolaniu bralaby juz wlasna porazke tego bloku za cudzy
    dlug i prog przesunalby sie z trzech porazek na cztery.

    Powodzenie zeruje licznik globalnie, wiec gdy biezaca wartosc spadnie
    ponizej zapisanej bazy, baza traci sens i wraca do zera — inaczej blok po
    sukcesie liczylby porazki od wartosci ujemnej i hamulec nie zadzialalby
    juz nigdy.
    """
    import browser as _b

    biezacy = _b.pod_rzad_nieudanych(co)
    baza = _BAZA_HAMULCA.setdefault(na_co, biezacy)
    if biezacy < baza:
        baza = _BAZA_HAMULCA[na_co] = 0
    return biezacy - baza


def rytm(co: str, na_co: str, stan: dict) -> bool:
    """Przerwa MIEDZY dwoma dzialaniami tego samego rodzaju.

    Trzeci raz ta sama wada, tym razem zamknieta w jednym miejscu dla wszystkich
    blokow. Przerwa byla odsypiana PO dzialaniu, wiec:

      1. po OSTATNIEJ notce w bloku agent spal jeszcze 45-90 minut, choc nie
         mial juz czego robic — to jest dokladnie ta sama usterka, ktora
         naprawilem wczesniej dla restackow i ktorej wtedy nie poszukalem
         nigdzie indziej;
      2. sen zaczynal sie BEZ pytania, czy sie zmiesci. `zostal_czas` mowilo
         tylko „czy zostala jakakolwiek sekunda", wiec przepuszczalo
         dziewiecdziesieciominutowa przerwe przy dwudziestu minutach na zegarze.

    Teraz przerwa jest najpierw losowana, potem sprawdzana wobec konca
    przebiegu, i dopiero wtedy odsypiana — a pierwsze dzialanie w przebiegu nie
    czeka na nic, bo nie ma na co.

    Ta sama funkcja trzyma HAMULEC po serii porazek, liczony PER BLOK (`na_co`),
    nie per rodzaj dzialania — patrz `_BAZA_HAMULCA` i `_pod_rzad_w_bloku`.
    """
    import stages as _s

    # BAZA HAMULCA ZAPISUJE SIE TU, PRZED wczesnym wyjsciem — patrz
    # `_pod_rzad_w_bloku`. Blok ma liczyc od stanu, w jakim go zastal, a nie od
    # stanu po swojej wlasnej pierwszej probie.
    pod_rzad = _pod_rzad_w_bloku(co, na_co)

    if not stan.get(co):
        return zostal_czas(na_co)
    przerwa = _s.losuj_odstep(co)

    # WYCOFANIE PO SERII PORAZEK — reakcja W TRAKCIE, nie dopiero w analizie.
    #
    # Zmierzone 30 sierpnia na sciezce notkowej: pierwsza akcja w serii psula
    # sie w 10 procentach, druga w 31, czwarta w 50. Przy takim rozkladzie
    # czwarta proba pod rzad jest rzutem moneta za oplacony tekst, a przebieg
    # szedl dalej, bo nikt nie liczyl porazek POD RZAD.
    #
    # Dwie z rzedu: podwajamy przerwe. Tempo jest jedyna zmienna, ktora
    # pokrywa sie z awaryjnoscia, wiec zwolnienie jest jedyna rzecza, ktora
    # mozemy zrobic natychmiast i bez zgadywania przyczyny.
    # Trzy z rzedu: konczymy ten blok. Nie kasujemy dnia — kolejny przebieg
    # zaczyna z czystym licznikiem i moze sie okazac, ze to bylo chwilowe.
    if pod_rzad >= 3:
        print("  [wycofanie] %s: trzy porazki pod rzad — koncze blok %s,"
              " nastepny przebieg sprobuje od nowa" % (co, na_co), flush=True)
        return False
    if pod_rzad >= 2:
        przerwa *= 2
        print("  [wycofanie] %s: dwie porazki pod rzad — przerwa %.0f min"
              " zamiast zwyklej" % (co, przerwa / 60), flush=True)

    if not zostal_czas(na_co, przerwa):
        return False
    _s.odczekaj(co, przerwa)
    return True


def ile_notek_na_przebieg(udzial: float | None = None) -> int:
    """Ile notek wchodzi w JEDEN przebieg — z liczb, nie z pamieci.

    Sufit notek jest CZASOWY: budzet przebiegu razy udzial na notki, podzielony
    przez czas dzialania plus przerwy. Wychodzi dwa i to jest cala przyczyna,
    dla ktorej dziesiec notek na dobe wymaga pieciu przebiegow co do jednego.
    Liczba nie jest nigdzie wpisana, bo wpisana rozjechala by sie przy pierwszej
    zmianie limitu czasu albo odstepu — a rozjazd wyszedl by dopiero z pomiaru
    doby, ktora zostala w plecy.

    NAJDLUZSZA PRZERWA, NIE SREDNIA. Przerwa jest losowa; sufit, ktory wchodzi
    tylko przy szczesliwym losowaniu, nie jest sufitem. Ta liczba ma znaczyc
    „tyle wejdzie ZAWSZE".
    """
    import stages as _s

    if udzial is None:
        udzial = config.UDZIAL_CZASU_NA_NOTKI
    budzet = max(60, config.LIMIT_CZASU_PRZEBIEGU_S - config.ZAPAS_CZASU_S) * udzial
    _, gora = _s.zakres_odstepu("notka")
    ile = 0
    while True:
        nastepne = ile + 1
        potrzeba = (nastepne * config.CZAS_DZIALANIA_S
                    + max(0, nastepne - 1) * gora)
        if potrzeba > budzet:
            return ile
        ile = nastepne


def zmiesci_sie(rodzaj: str, ile: int, udzial: float = 1.0) -> int:
    """Ile z zaplanowanych dzialan NAPRAWDE zmiesci sie w czasie przebiegu.

    Rozdzielnik dzielil dzienna norme, nie patrzac na zegar. Po wydluzeniu
    odstepow miedzy notkami do 45-90 minut wieczorna rutyna dostala cztery notki
    — od trzech do szesciu godzin samego czekania przy budzecie 2h15. Zdazyla
    jedna i do komentarzy nie doszla w ogole.

    Obietnica, ktorej nie da sie dotrzymac, jest gorsza od mniejszej: blokuje
    reszte przebiegu. Lepiej wystawic dwie notki i czternascie komentarzy niz
    obiecac cztery notki i nie zrobic nic poza jedna.
    """
    import time

    import stages as _s

    if _KONIEC_CZASU is None or ile <= 0:
        return ile
    # PRZERWA Z TEGO SAMEGO ZRODLA, CO SEN — patrz `stages.zakres_odstepu`.
    # Przy nadrabianiu obowiazuje krotsza; czytanie jej wprost z `ODSTEPY`
    # dawalo plan na jednej liczbie i sen na drugiej.
    dol, gora = _s.zakres_odstepu(rodzaj)
    odstep = (dol + gora) / 2
    zostalo = max(0.0, _KONIEC_CZASU - time.time()) * udzial

    # PRZERW JEST O JEDNA MNIEJ NIZ DZIALAN. Przy dwoch notkach czekamy raz, nie
    # dwa — pierwsza wersja liczyla przerwe po kazdej i wychodzilo o polowe za malo.
    def potrzeba(n: int) -> float:
        return n * config.CZAS_DZIALANIA_S + max(0, n - 1) * odstep

    mozliwe = ile
    while mozliwe > 0 and potrzeba(mozliwe) > zostalo:
        mozliwe -= 1
    if mozliwe < ile:
        print(f"  [czas] {rodzaj}: {ile} sie nie zmiesci, biore {mozliwe}"
              f" (odstep ~{odstep / 60:.0f} min, zostalo {zostalo / 60:.0f} min)",
              flush=True)
    return mozliwe


def ile_przebiegow_zostalo(conn) -> int:
    """Ile przebiegow dnia jeszcze bedzie, wliczajac biezacy.

    Sluzy do dzielenia dziennej normy. Liczymy przebiegi ZAKONCZONE dzis, wiec
    ten, ktory wlasnie trwa, jeszcze sie nie liczy — i dobrze, bo ma cos wziac.

    Przebieg PRZERWANY LICZY SIE TAK SAMO jak udany, i to jest cala pointa.
    Odwrotna regula („FAILED nie zabiera slotu") brzmiala jak nadrabianie, a
    dzialala na odwrot: skoro nie podbijala `zamkniete`, to `5 - zamkniete` bylo
    WIEKSZE i kolejne przebiegi braly MNIEJ. Zmierzone uruchomieniem tej funkcji
    na spreparowanych stanach 2 wrzesnia 2026, przy budzecie 20 komentarzy:
    0 porazek -> 0/20 niewykonane, 1 porazka -> 4/20, 2 porazki -> 8/20,
    3 porazki -> 12/20. Na produkcji zaszlo to 19 sierpnia: ostatni przebieg
    doby podzielil 15 pozostalych komentarzy przez dwa i zostawil siedem.
    Odtworzone na 60 przebiegach: dzielnik byl za duzy w 7 z nich.

    Liczy sie kazdy przebieg ZAKONCZONY — DONE, FAILED albo zamkniety przez
    kontrole zdrowia (`STALE`, trzecia klasa, o ktorej stara regula nie
    wspominala). Biezacy ma `finished_at` puste, wiec sam siebie nie policzy
    i nadal ma co wziac.

    LICZYMY PO OBU DATACH, nie tylko po `finished_at`. Termin 23:40 dostaje do
    25 minut losowego opoznienia (`RandomizedDelaySec=1500`), wiec startuje
    nawet o 00:05 nastepnej doby — zmierzone: 31.08 o 00:00:45, 01.09 o
    00:12:40, a koniec po polnocy wypadl w 9 z 15 nocy. Suma obu warunkow nie
    pozwala takiemu przebiegowi zniknac z zadnej z dwoch dob.

    Nie pytamy systemd o harmonogram, choc to on odpala agenta. Godziny sa w pliku
    `.timer` i powtorzenie ich tutaj zlamaloby zasade jednej liczby w jednym
    miejscu — a rozjazd miedzy nimi wychodzilby dopiero po zmianie harmonogramu.
    """
    from datetime import datetime, timezone

    dzis = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    try:
        # TYLKO PRZEBIEGI PRODUKCYJNE. Przebieg sprawdzajacy (bez `--wyslij`)
        # nie wystawia niczego, wiec nie zajal slotu publikacyjnego — a licząc
        # go, dzielilismy dzienna norme przez przebiegi, ktore nie mialy prawa
        # nic wydac. 4 wrzesnia 2026 trzy sprawdzenia zabraly trzy z pieciu
        # slotow i dzien skonczyl sie na dwoch notkach z dziesieciu.
        #
        # Stara regula „przebieg PRZERWANY liczy sie tak samo" ZOSTAJE bez
        # zmian i dotyczy przebiegow produkcyjnych: tam czas naprawde uplynal.
        (zamkniete,) = conn.execute(
            "SELECT COUNT(*) FROM runs WHERE stage = 'dzien'"
            " AND finished_at IS NOT NULL"
            " AND COALESCE(tryb, 'produkcja') = 'produkcja'"
            " AND (started_at LIKE ? OR finished_at LIKE ?)",
            (f"{dzis}%", f"{dzis}%")).fetchone()
    except Exception:
        zamkniete = 0             # licznik nie moze zatrzymac przebiegu
    return max(1, config.PRZEBIEGOW_DZIENNIE - int(zamkniete))


# --- KRYTERIUM DOBORU CELU ---------------------------------------------------
#
# DZIEN, W KTORYM KONTO PRZESTALO PISAC O CZYM INNYM. 25 sierpnia 2026 konto
# zostalo przestawione na AI. Historia komentarzy `gdzie_komentowalismy.json`
# pamieta jednak WSZYSTKO, co bylo przedtem — zmierzone 1 wrzesnia 2026:
# 94 hosty, z czego 53 (58 procent) ma ostatni komentarz sprzed tej daty i sa
# to blogi o jedzeniu, zdrowiu, modzie i literaturze.
#
# TE 53 NIE SA NEUTRALNYM TLEM PULI. Obserwowanie wysyla im powiadomienie
# mailem, ktore sciaga ich na nasz profil — a nasza lista obserwowanych jest
# publiczna i Substack nie daje jej ukryc (subskrypcje maja ustawienie
# prywatnosci, obserwacje nie). Losowanie z calosci znaczylo wiec: w 58
# przypadkach na 100 zapraszamy na profil o AI kogos, kto czytal u nas
# o czym innym, i zostawiamy po sobie publiczny slad.
PRZESTAWIENIE_KONTA_NA_AI = "2026-08-25"

# NAJKROTSZY ZMIERZONY ZBIEG NAZWY Z HOSTEM TO `ixcarus` — 7 znakow. Prog 6
# jest wiec ponizej wszystkiego, co dzis dziala, i odcina wylacznie zbiegi
# tak krotkie, ze byly by przypadkiem (np. osoba „Post" i host `post.substack.com`,
# ktory naprawde jest w naszej historii).
MIN_DLUGOSC_ZBIEGU = 6

# --- HAMULEC NA ODRUCH „TY MNIE POLUBILES, JA CIE OBSERWUJE" -----------------
#
# Odkad `browser.dopisz_skutki` zapisuje UCHWYT reagujacego, ten czlowiek moze
# byc celem WPROST. To zdejmuje sufit z poziomu pierwszego — i dokladnie
# dlatego wymaga hamulca, ktorego przedtem nie bylo po co stawiac.
#
# CO SIE STANIE BEZ HAMULCA, POLICZONE NA PRODUKCJI (1 wrzesnia 2026,
# `agent-v2/data/dziennik.jsonl`, 635 wierszy, 199 wpisow `skutek`):
#
#   * `dopisz_skutki` chodzi w bloku 1 tego samego przebiegu, w ktorym bloki
#     3c i 3d obserwuja i subskrybuja — kilka minut pozniej, ten sam proces;
#   * opoznienie miedzy REAKCJA a jej zapisem: mediana 5,0 h, ale 24 z 199
#     zdarzen (12 procent) zapisalo sie w niecala godzine, najszybsze po
#     2 minutach. Czyli co osma reakcja bylaby odwzajemniona obserwacja
#     w ciagu godziny, a czasem w ciagu minut;
#   * naplyw nowych reagujacych: 69 osob w 18 dni, 27 w ostatnich 7 dniach,
#     czyli 3,9 na dobe. Budzet dzialan na cudzych profilach to
#     0,42 obserwacji + 0,51 subskrypcji = 0,93 na dobe (`config`,
#     przepuszczone przez `stages.budzet_dnia`).
#
# 3,9 wchodzi, 0,93 wychodzi — bez hamulca poziom reagujacych nie oproznilby
# sie NIGDY, a poziom hostow z naszej wlasnej historii czytania nie zostalby
# osiagniety ANI RAZU. Konto odpowiadalo by obserwacja na kazde polubienie
# i na nic innego. To jest ta „sztuczna lub nieautentyczna aktywnosc", ktora
# w regulaminie Substacka stoi jako powod usuwania kont.
#
# TRZY HAMULCE, KAZDY Z WLASNA LICZBA, ZADEN NIE UDAJE CZLOWIEKA.
#
# 1. ODSTEP. Reagujacy wchodzi do puli dopiero, gdy jego reakcja ma co
#    najmniej dobe. Prog jest DLUZSZY niz nasze wlasne opoznienie zapisu
#    (97 procent zdarzen zapisuje sie w mniej niz 24 h), wiec nikt nie moze
#    byc zaczepiony w tym przebiegu, ktory go zobaczyl — a to jedyny odruch,
#    ktory naprawde widac z zewnatrz.
# 2. PROG SYGNALU. Jedno polubienie to najtansza rzecz na Substacku i samo
#    bywa zaczepka. Zadamy DWOCH reakcji albo JEDNEJ, ktora wymagala pisania
#    (odpowiedz pod nasza notka albo pod naszym komentarzem). Zmierzone na
#    tych samych 69 osobach: 26 ma dwie reakcje lub wiecej, 21 nam
#    odpowiedzialo, suma zbiorow to 31 — czyli prog odsiewa 38 z 69.
# 3. NIE ZACZEPIAMY TYCH, KTORZY JUZ NAS CZYTAJA. Piec osob z tych 69 to
#    wpis `typ="follow"` (zaobserwowali NAS), piec to `free_subscription`
#    (zasubskrybowali NAS); dodatkowo 19 uchwytow stoi w `czytelnicy.jsonl`.
#    Obserwacja zwrotna w te strone nie poszerza zasiegu ani o jedna osobe,
#    a wyglada dokladnie jak automat odwzajemniajacy.
#
# ILE ZOSTAJE. Na produkcyjnych 69 osobach: 31 po progu, 26 po odsianiu
# naszych czytelnikow, 20 po odstepie doby. Naplyw spada z 3,9 na 1,1 na dobe
# — nadal wiecej niz budzet 0,93, dlatego dochodzi jeszcze PRZEPLOT (patrz
# `cele_wedlug_pierwszenstwa`), ktory oddaje co drugi slot hostom z historii.
ODSTEP_OD_REAKCJI_H = 24
MIN_REAKCJI_BEZ_ROZMOWY = 2

# Zdarzenia, ktore znacza „ta osoba nam ODPISALA", a nie „kliknela". Nazwy sa
# Substacka: `note_reply` pod nasza notka, `comment_reply` pod naszym
# komentarzem. Dopasowanie po fragmencie, bo lista zamknieta juz raz zawiodla
# w tym samym pliku — patrz komentarz o `note_restack` w `dopisz_skutki`.
FRAGMENT_ROZMOWY = "reply"

# Zdarzenia, ktore znacza „ta osoba juz nas czyta". Wtedy nie ma czego
# zdobywac: obserwacja zwrotna nie poszerza zasiegu, tylko domyka petle.
REAKCJE_JUZ_CZYTA = ("follow", "free_subscription", "paid_subscription")


def _slug(tekst: str) -> str:
    """Nazwa do porownywania: same litery i cyfry ASCII, malymi.

    Znaki spoza ASCII wypadaja celowo — „Eunnuri (은누리) Lee" ma zostac
    `eunnurilee`, bo tak samo nazywa sie host tej osoby.
    """
    import re

    return re.sub(r"[^a-z0-9]", "", str(tekst or "").lower())


def _slug_hosta(host: str) -> str:
    """Pierwszy czlon adresu jako slug: `www.ryanpuzycki.com` -> `ryanpuzycki`."""
    h = str(host or "").strip().lower().rstrip("/")
    if h.startswith("www."):
        h = h[4:]
    return _slug(h.split(".")[0])


def _reakcje_z_dziennika() -> tuple[set[str], dict[str, dict]]:
    """Jeden przebieg po dzienniku, dwie odpowiedzi o tych samych ludziach.

    Oddaje `(slugi_nazw, po_uchwycie)`:

      * `slugi_nazw` — do STAREJ drogi, ktora zestawia nazwe wyswietlana ze
        slugiem hosta z historii komentarzy. Ta droga trafia 7 osob z 69 —
        ale to ZASIEG PRZYRZADU, NIE ZBIEZNOSC, i kto cytuje „7 z 69" jako
        miare wplywu komentarzy, cytuje slepote tego sita. Zmierzone
        2 wrzesnia 2026: na 10 parach (nazwa, uchwyt), ktore znamy z pola
        `uchwyty`, rownosc slug(nazwa) == slug(hosta) trafia 5 razy na 10
        (`chaosengine2026` to „Chaos Engine", `theaioperators` to „Sherif
        Saad", „Thor" wypada na progu dlugosci). Porownanie nazwy reagujacego
        z polem `publikacja` z dziennika — ktore trzyma NAZWE publikacji,
        a nie host — daje 26 z 73. Najwiekszy reagujacy, „Chaos Engine"
        (112 z 279 zetkniec, 40 procent), JEST publikacja, pod ktora
        komentowalismy 29 sierpnia, a stary przyrzad go nie widzi.
        Droga zostaje, bo dziala takze dla 199 wpisow sprzed 1 wrzesnia 2026,
        ktore uchwytu nie maja i nigdy nie dostana (`dopisz_skutki` pomija
        zdarzenia juz zapisane, wiec historii nie da sie uzupelnic wstecz);
      * `po_uchwycie` — {uchwyt: {"ile", "rozmowa", "juz_czyta", "ostatnia"}},
        czyli NOWA droga: reagujacy jako cel wprost.

    TRZY STANY POLA `uchwyty`, I KAZDY ZNACZY CO INNEGO. Brak klucza to wpis
    sprzed poprawki („nie wiem"), `[]` to zdarzenie bez nadawcow, a `None`
    w srodku listy to jeden konkretny czlowiek, ktorego uchwytu Substack nie
    podal. Zaden z tych trzech nie jest bledem i zaden nie moze wywalic
    doboru celu — wiec czytamy defensywnie i po prostu pomijamy.

    NAZWA I UCHWYT SA PARAMI Z KONSTRUKCJI, ale ufamy temu tylko wtedy, gdy
    obie listy maja te sama dlugosc. `browser.dopisz_skutki` buduje je z jednej
    listy par, wiec rowna dlugosc jest tam gwarantowana; nierowna oznacza wpis
    z innego zrodla albo recznie ruszany plik, a wtedy `kto[i]` i `uchwyty[i]`
    moglyby byc roznymi osobami. Cel wygladajacy na zmierzony, a nie bedacy
    nim, jest gorszy od braku celu — patrz `tests/test_uchwyt_reakcji.py`.
    """
    import json as _json

    import browser

    slugi: set[str] = set()
    po_uchwycie: dict[str, dict] = {}
    moj = _slug(config.SUBSTACK_HANDLE)
    try:
        if not browser.DZIENNIK.exists():
            return slugi, po_uchwycie
        for linia in browser.DZIENNIK.read_text(encoding="utf-8").splitlines():
            linia = linia.strip()
            if not linia:
                continue
            try:
                wpis = _json.loads(linia)
            except ValueError:
                continue          # jedna zepsuta linia nie psuje calej reszty
            if not isinstance(wpis, dict) or wpis.get("rodzaj") != "skutek":
                continue
            kto = list(wpis.get("kto") or [])
            for nazwa in kto:
                s = _slug(nazwa)
                if len(s) >= MIN_DLUGOSC_ZBIEGU:
                    slugi.add(s)
            uchwyty = wpis.get("uchwyty")
            if not isinstance(uchwyty, list) or len(uchwyty) != len(kto):
                continue          # stary wpis albo rozjazd — nie zgadujemy
            typ = str(wpis.get("typ") or "")
            kiedy = str(wpis.get("kiedy_zdarzenia") or wpis.get("kiedy") or "")
            for uchwyt in uchwyty:
                uchwyt = str(uchwyt or "").strip().lstrip("@")
                if not uchwyt:
                    continue      # `None` znaczy „tej osoby nie umiem nazwac"
                # MY SAMI JESTESMY W TYM KANALE. Zmierzone na produkcji:
                # 9 zdarzen `scheduled_note_sent` ma w polu `kto` wpisane
                # „Nothing Is Accidental", czyli nas — Substack melduje w tym
                # samym kanale, ze nasza zaplanowana notka poszla. Dopoki cel
                # wychodzil z rownosci nazwy z hostem, bronil nas przed tym
                # odsiew `host == moj_host`; przy uchwycie WPROST agent
                # probowalby zaobserwowac wlasny profil.
                if _slug(uchwyt) == moj:
                    continue
                stan = po_uchwycie.setdefault(
                    uchwyt, {"ile": 0, "rozmowa": False,
                             "juz_czyta": False, "ostatnia": ""})
                stan["ile"] += 1
                if FRAGMENT_ROZMOWY in typ:
                    stan["rozmowa"] = True
                if typ in REAKCJE_JUZ_CZYTA:
                    stan["juz_czyta"] = True
                if kiedy > stan["ostatnia"]:
                    stan["ostatnia"] = kiedy
    except OSError:
        pass                      # brak dziennika to pusta wiedza, nie awaria
    return slugi, po_uchwycie


def kogo_juz_dotknelismy() -> set[str]:
    """Slugi nazw ludzi, ktorzy zareagowali na NASZA tresc — z dziennika.

    ## Po co ta droga zostaje, skoro reagujacy ma juz uchwyt

    Bo 199 wpisow `skutek` sprzed 1 wrzesnia 2026 uchwytu NIE MA i nie
    dostanie: `browser.dopisz_skutki` pomija zdarzenia, ktore juz zapisal, wiec
    kanalu aktywnosci nie da sie odczytac po raz drugi po to samo. Te 69 osob
    zostaje wiec na zawsze widoczne wylacznie przez nazwe — i ta droga trafia
    z nich 7, z czego po odsiewie tematycznym 3.

    Wpisy `rodzaj="skutek"` to jedyna zmierzona przeslanka, jaka mamy o tym,
    skad biora sie czytelnicy: 11 z 19 naszych czytelnikow zostawilo wczesniej
    taki slad, a 0 z 19 to konto, ktore MY zasubskrybowalismy.

    CO TA DROGA UMIE, A CZEGO NIE. Umie tylko PODNIESC host, ktory i tak jest
    w historii naszych komentarzy — nie potrafi zrobic celu z osoby, ktorej
    nazwa nie sklada sie na adres. Nowa droga (`reagujacy_jako_cele`) potrafi,
    bo dostaje uchwyt wprost. Obie zyja obok siebie i licza sie osobno
    w `rachunek`, zeby bylo widac, ktora naprawde cos daje.
    """
    return _reakcje_z_dziennika()[0]


def nasi_czytelnicy() -> set[str]:
    """Uchwyty ludzi, ktorzy JUZ nas czytaja — z `czytelnicy.jsonl`. Tylko odczyt.

    Po co: zaczepianie ich nie poszerza zasiegu ani o jedna osobe, a wyglada
    dokladnie jak automat odwzajemniajacy — patrz hamulec nr 3 przy
    `ODSTEP_OD_REAKCJI_H`.

    SUMA ZE WSZYSTKICH ZRZUTOW, NIE OSTATNI. Kto raz nas czytal, ten nas zna;
    zniknieciecie z ostatniego zrzutu znaczy najczesciej, ze przeszedl miedzy
    zakladkami (Substack pokazuje osobe obserwujaca I subskrybujaca wylacznie
    w „Subscribers" — zmierzone na przypadku „Leonard", patrz
    `browser.kto_nas_czyta`), a nie ze przestal nas czytac.

    ZRZUT OKROJONY NIE JEST DOWODEM NA NIEOBECNOSC, ale nam to nie szkodzi:
    ta funkcja buduje sume, wiec brakujaca zakladka moze najwyzej NIE DODAC
    kogos, kogo dodal inny zrzut. Blad w te strone kosztuje jedno wejscie na
    profil; blad w druga skreslalby cel bez powodu.
    """
    import json as _json

    import browser

    uchwyty: set[str] = set()
    try:
        if not browser.CZYTELNICY.exists():
            return uchwyty
        for linia in browser.CZYTELNICY.read_text(encoding="utf-8").splitlines():
            linia = linia.strip()
            if not linia:
                continue
            try:
                zrzut = _json.loads(linia)
            except ValueError:
                continue
            if not isinstance(zrzut, dict):
                continue
            for grupa in ("obserwujacy", "subskrybenci"):
                for osoba in zrzut.get(grupa) or []:
                    if not isinstance(osoba, dict):
                        continue
                    u = str(osoba.get("uchwyt") or "").strip().lstrip("@")
                    if u:
                        uchwyty.add(u)
    except OSError:
        pass                      # brak pliku to pusta wiedza, nie awaria
    return uchwyty


def reagujacy_jako_cele() -> tuple[list[str], dict]:
    """Ludzie, ktorzy zareagowali na nasza tresc, jako CELE WPROST. Zero sieci.

    Oddaje `(adresy, rachunek)`. Adres ma postac `<uchwyt>.substack.com`,
    i to jest decyzja, nie skrot — uzasadnienie nizej.

    ## Dlaczego reagujacy wchodzi do puli, a nie tylko podnosi kogos w niej

    Do 1 wrzesnia 2026 poziom pierwszy tylko PODNOSIL hosty, ktore i tak byly
    w historii naszych komentarzy. Znaczylo to, ze osoba, ktora polubila nasza
    notke, ale pod ktorej publikacja nigdy nie komentowalismy, byla dla doboru
    celu niewidzialna — zmierzone: 62 z 69 takich osob. Uchwyt zmienia to
    wprost: mamy czym ja zaadresowac, wiec nie ma po co udawac, ze jej nie ma.

    ODSIEW TEMATYCZNY JEJ NIE DOTYCZY, i to tez jest swiadome. Granica
    `PRZESTAWIENIE_KONTA_NA_AI` pyta „czy czytalismy ich PO tym, jak konto
    zaczelo pisac o AI" — bo host z historii moze pochodzic sprzed zmiany
    tematu. Reagujacy nie ma tego problemu: on zareagowal na TE tresc, ktora
    konto wystawia dzis. Sam jest swiezszym dowodem niz data komentarza.

    ## Dlaczego adres, a nie sam uchwyt

    Cala dalsza droga w `obserwuj` i `subskrybuj` bierze HOST i sama wyprowadza
    z niego uchwyt. Wsadzenie golego uchwytu do tej listy weszlo by w
    `browser.uchwyt_publikacji("hedleyrees")`, ktore dla nazwy bez kropki
    otwiera sesje przegladarki i pyta `https://hedleyrees/api/v1/posts` —
    czyli adres, ktorego nie ma. Postac `<uchwyt>.substack.com` przechodzi
    natomiast przez cala droge BEZ ANI JEDNEGO ZAPYTANIA:
    `uchwyt_publikacji` skraca ja z powrotem do uchwytu jednym `split`,
    `czy_juz_obserwujemy` i `czy_juz_subskrybujemy` porownuja uchwyt
    z uchwytem, a `obserwuj_profil` i `zasubskrybuj` i tak ida na
    `substack.com/@uchwyt`. POD SAM TEN ADRES NIC NIGDY NIE WCHODZI — jest
    formatem wewnetrznym, nie obietnica, ze taka publikacja istnieje.

    CO Z TEGO WYNIKA I CZEGO NIE UDAJE. Reagujacy, ktory nie ma wlasnej
    publikacji, nie ma tez przycisku „Subscribe" — blok subskrypcji wejdzie
    u niego raz, zapisze „nie ma przycisku subskrypcja" i `kogo_juz_subskrybujemy`
    zamknie go na zawsze. Kosztuje to JEDNO wejscie na profil, raz na osobe,
    i jest dokladnie tym samym, co dzis kosztuje `newyorker`. Obserwowanie
    dziala u kazdego, bo nie wymaga publikacji.
    """
    from datetime import datetime, timedelta, timezone

    _, po_uchwycie = _reakcje_z_dziennika()
    czytelnicy = nasi_czytelnicy()
    granica = (datetime.now(timezone.utc)
               - timedelta(hours=ODSTEP_OD_REAKCJI_H)).isoformat()[:19]

    slabi = swiezy = juz_czytaja = 0
    adresy: list[str] = []
    for uchwyt, stan in sorted(po_uchwycie.items()):
        if stan["juz_czyta"] or uchwyt in czytelnicy:
            juz_czytaja += 1
            continue
        if stan["ile"] < MIN_REAKCJI_BEZ_ROZMOWY and not stan["rozmowa"]:
            slabi += 1
            continue
        # ODSTEP LICZY SIE OD REAKCJI, NIE OD JEJ ZAPISU. `kiedy_zdarzenia` to
        # czas, ktory widzi czlowiek po drugiej stronie; `kiedy` to godzina
        # naszego przebiegu i o niej on nie wie nic. Reakcja bez czytelnej daty
        # CZEKA — brak daty nie moze byc przepustka, bo to jedyny warunek,
        # ktory stoi miedzy nami a odruchem.
        if not stan["ostatnia"] or stan["ostatnia"][:19] > granica:
            swiezy += 1
            continue
        adresy.append("%s.substack.com" % uchwyt)
    return adresy, {
        "reagujacy_z_uchwytem": len(po_uchwycie),
        "reagujacy_juz_czyta": juz_czytaja,
        "reagujacy_slabi": slabi,
        "reagujacy_swiezy": swiezy,
        "reagujacy": len(adresy),
        # PROGI JADA W RACHUNKU, A NIE JAKO GLOBALNE STALE. Bloki `obserwuj`
        # i `subskrybuj` sa w testach WYCINANE z `run.py` przez `ast`
        # i uruchamiane w wasskiej przestrzeni nazw — kazda stala, po ktora
        # blok siega bezposrednio, musi tam byc dopisana recznie i cicho
        # wywraca test przy nastepnej zmianie. Liczba, ktora blok tylko
        # drukuje, ma isc razem z reszta rachunku.
        "odstep_h": ODSTEP_OD_REAKCJI_H,
        "prog_reakcji": MIN_REAKCJI_BEZ_ROZMOWY,
    }


def _przeplot(pierwsza: list[str], druga: list[str]) -> list[str]:
    """Na przemian z dwoch list; gdy jedna sie konczy, druga idzie dalej.

    Nie `pierwsza + druga`, bo przy budzecie 0,93 dzialania na dobe i naplywie
    1,1 reagujacego na dobe druga lista nie zostalaby osiagnieta nigdy — patrz
    rachunek przy `cele_wedlug_pierwszenstwa`.
    """
    wynik: list[str] = []
    for i in range(max(len(pierwsza), len(druga))):
        if i < len(pierwsza):
            wynik.append(pierwsza[i])
        if i < len(druga):
            wynik.append(druga[i])
    return wynik


def cele_wedlug_pierwszenstwa(historia: dict) -> tuple[list[str], dict]:
    """Hosty do zaczepienia, w kolejnosci pierwszenstwa. Zero sieci.

    Zwraca `(kandydaci, rachunek)`. `rachunek` jest po to, zeby blok mial co
    wydrukowac i czym uzasadnic ZERO — pusta pula z podanym powodem jest
    uczciwa, pusta pula bez powodu wyglada jak blok, ktory sie nie odbyl.

    ## Co bylo przedtem

    `random.shuffle` na CALEJ historii komentarzy. Zadnego kryterium: ani
    wielkosci, ani tematu, ani jezyka, ani swiezosci. Skutek zmierzony
    1 wrzesnia 2026: z 12 kont, ktorym dalismy subskrypcje, odwzajemnilo sie
    zero, a mediana ich wielkosci to ~5300 subskrybentow (skrajne 348 000
    i 111 000) — czyli los systematycznie prowadzil nas do duzych kont, dla
    ktorych jestesmy szumem.

    ## Trzy poziomy, z czego jeden jest twardy, a jeden slabszy niz w zamysle

    0. WPROST: czlowiek, ktory zareagowal na nasza tresc i ma zapisany uchwyt
       (`reagujacy_jako_cele`). To nie jest juz podnoszenie kogos z puli, tylko
       ROZSZERZENIE puli o ludzi, ktorych w niej nigdy nie bylo — 62 z 69
       reagujacych nie ma w historii naszych komentarzy zadnego hosta.
    1. NAJMOCNIEJ Z HOSTOW: host, ktorego nazwa zgadza sie z kims, kto juz
       zareagowal na nasza tresc (`kogo_juz_dotknelismy` — i tam stoi, ile
       z tego naprawde da sie wyprowadzic: 7 osob z 69).
    2. POTEM: host z komentarzem od `PRZESTAWIENIE_KONTA_NA_AI` wlacznie.
       41 z 94 hostow na dzien wdrozenia.
    3. NIGDY: host, ktorego OSTATNI komentarz jest starszy. 53 z 94.

    ## Poziom 0 NIE zjada calej puli, i to jest osobna decyzja

    Reagujacych przybywa 3,9 na dobe, a po hamulcach 1,1 (patrz
    `ODSTEP_OD_REAKCJI_H`). Budzet dzialan na cudzych profilach to 0,93 na
    dobe. Gdyby poziom 0 szedl w calosci przed hostami, poziom 2 nie zostalby
    osiagniety ANI RAZU — konto przestaloby obserwowac kogokolwiek, kogo
    naprawde czyta, i odpowiadaloby wylacznie na reakcje.

    Dlatego pula powstaje PRZEPLOTEM: reagujacy, host, reagujacy, host.
    Pierwszy slot nadal nalezy do reagujacego (to najmocniejszy sygnal, jaki
    mamy), ale co drugi wraca do historii czytania — przy budzecie ponizej
    jednego dzialania na dobe znaczy to mniej wiecej co drugi dzien. Gdy
    ktorakolwiek lista sie konczy, druga idzie dalej bez przerw.

    Poziom 3 dziala dokladnie tak, bo `kanal.zapamietaj_komentarz` NADPISUJE
    date przy kazdym komentarzu. Wartosc jest wiec zawsze data OSTATNIEGO
    komentarza, a `data < granica` znaczy „nie komentowalismy tam ani razu po
    przestawieniu konta" — bez potrzeby trzymania calej historii dat.

    HOST BEZ CZYTELNEJ DATY TEZ WYPADA. Nie dlatego, ze cos o nim wiemy, tylko
    dlatego, ze nie wiemy nic: cena pomylki jest niesymetryczna. Falszywe
    odsianie kosztuje jednego kandydata z puli, ktora i tak rosnie o okolo
    piec hostow dziennie; falszywe dopuszczenie wysyla maila komus, kogo
    przestalismy czytac.

    LOS ZOSTAJE, ALE JUZ TYLKO WEWNATRZ POZIOMU. Stala kolejnosc byla by tu
    gorsza niz los: agent codziennie zaczynalby od tego samego konca listy,
    a rowny rytm to jedyny podpis automatu, ktorego Substack nie musi nawet
    szukac. Los rozstrzyga wiec remisy w obrebie poziomu, a nie to, ktory
    poziom idzie pierwszy.
    """
    import random

    moj_host = "%s.substack.com" % config.SUBSTACK_HANDLE
    po, przed = [], []
    for host, kiedy in (historia or {}).items():
        if not host or host == moj_host:
            continue
        if str(kiedy or "")[:10] >= PRZESTAWIENIE_KONTA_NA_AI:
            po.append(host)
        else:
            przed.append(host)

    reagujacy, rachunek = reagujacy_jako_cele()
    # TEN SAM CZLOWIEK NIE MOZE STAC W PULI DWA RAZY. `hedleyrees` jest
    # jednoczesnie reagujacym i hostem `hedleyrees.substack.com` z historii
    # komentarzy — bez tego odsiewu poszedlby przez dwa poziomy naraz i zjadl
    # dwa sloty na jednym profilu. Porownujemy slugiem, bo host z historii bywa
    # wlasna domena (`www.ryanpuzycki.com` to `puzycki`... i akurat tam slug
    # NIE zbiega sie z uchwytem — dlatego to sito lapie tylko czesc, a reszte
    # domyka `czy_juz_obserwujemy` po rozwiazaniu uchwytu).
    juz_w_reakcjach = {_slug_hosta(a) for a in reagujacy}
    # LICZBY DO `rachunek` BIERZEMY SPRZED ODSIEWU DUBLI. Inaczej pusta pula
    # tlumaczylaby sie krotsza historia, niz naprawde mamy — a to jest ta sama
    # klasa klamstwa, przed ktora broni `powod_pustej_puli`.
    ilu_po, ilu_przed = len(po), len(przed)
    po_odsianiu = [h for h in po if _slug_hosta(h) not in juz_w_reakcjach]
    zdublowani = ilu_po - len(po_odsianiu)
    po = po_odsianiu

    dotkneli = kogo_juz_dotknelismy()
    ze_skutkiem = [h for h in po if _slug_hosta(h) in dotkneli]
    reszta = [h for h in po if _slug_hosta(h) not in dotkneli]
    # LOS ZOSTAJE, ALE JUZ TYLKO WEWNATRZ POZIOMU — takze wsrod reagujacych.
    # Kolejnosc „od najswiezszej reakcji" byla by tu najgorsza z mozliwych:
    # to dokladnie ten wzorzec, ktory hamulce maja rozbroic.
    random.shuffle(reagujacy)
    random.shuffle(ze_skutkiem)
    random.shuffle(reszta)
    hosty = ze_skutkiem + reszta
    rachunek.update({
        "wszystkich": ilu_po + ilu_przed,
        "sprzed_przestawienia": ilu_przed,
        "po_przestawieniu": ilu_po,
        "ze_skutkiem": len(ze_skutkiem),
        "zdublowani": zdublowani,
    })
    return _przeplot(reagujacy, hosty), rachunek


def powod_pustej_puli(rachunek: dict) -> str:
    """Zdanie do dziennika, gdy po odsianiu nie zostal nikt.

    Zero z powodem jest uczciwe; zero udajace wynik nie jest. A powod musi
    niesc LICZBY, bo za pol roku nikt nie odtworzy, czy pula byla pusta, bo
    historia byla krotka, czy dlatego, ze cala wpadla w odsiew tematyczny.

    PO ROZSZERZENIU PULI ZDANIE MUSI MIEC OBA POZIOMY. Od 1 wrzesnia 2026
    kandydat moze przyjsc z historii komentarzy ALBO z reakcji na nasza tresc,
    i kazdy z tych dwoch ma wlasny odsiew. Zero mowiace tylko o hostach
    byloby juz zerem bez powodu — czyli dokladnie tym, przed czym ta funkcja
    powstala, tylko o jedno pietro wyzej.
    """
    return ("pula pusta po odsianiu: %d hostow w historii, %d sprzed"
            " przestawienia konta na AI (%s), %d po nim"
            "; reagujacych z uchwytem %d, z tego %d juz nas czyta,"
            " %d ponizej progu %d reakcji (bez odpowiedzi),"
            " %d mlodszych niz %d h, w puli %d"
            % (rachunek.get("wszystkich", 0),
               rachunek.get("sprzed_przestawienia", 0),
               PRZESTAWIENIE_KONTA_NA_AI,
               rachunek.get("po_przestawieniu", 0),
               rachunek.get("reagujacy_z_uchwytem", 0),
               rachunek.get("reagujacy_juz_czyta", 0),
               rachunek.get("reagujacy_slabi", 0), MIN_REAKCJI_BEZ_ROZMOWY,
               rachunek.get("reagujacy_swiezy", 0), ODSTEP_OD_REAKCJI_H,
               rachunek.get("reagujacy", 0)))


def znane_za_duze() -> set[str]:
    """Uchwyty, ktore JUZ ZMIERZYLISMY jako za duze (4.10.2026). Z dziennika, bez sieci.

    Pula kandydatow prowadzi glownie do kont, dla ktorych jestesmy szumem, i
    bez pamieci kazdy przebieg mierzylby tych samych wielkich kont od nowa,
    zjadajac nimi okno przegladania (`SUBSKRYPCJE_MAKS_OGLADANYCH`). Konto raz
    zmierzone na setki tysiecy nie zejdzie ponizej sufitu.

    NIE SKRESLA NIKOGO NA ZAWSZE: blok subskrypcji PRZESUWA takich kandydatow na
    koniec kolejki, a nie wyrzuca — gdy nie ma nikogo innego, wracaja do gry i
    dostaja normalne sprawdzenie (sufit i tak zapyta o aktualny rozmiar). Nie
    obejmuje „nie ma profilu publicznego (404)": brak profilu bywa chwilowy, a
    „nie wiem" nie ma sie zapisywac jak pomiar.
    """
    import json as _json
    import browser

    duzi: set[str] = set()
    try:
        if not browser.DZIENNIK.exists():
            return duzi
        for linia in browser.DZIENNIK.read_text(encoding="utf-8").splitlines():
            linia = linia.strip()
            if not linia:
                continue
            try:
                wpis = _json.loads(linia)
            except ValueError:
                continue
            if not isinstance(wpis, dict):
                continue
            if wpis.get("rodzaj") not in ("subskrypcja_pominieta",
                                          "obserwacja_pominieta"):
                continue
            if str(wpis.get("powod") or "") != browser.POWOD_ZA_DUZY:
                continue
            komu = str(wpis.get("komu") or "").strip().lstrip("@")
            if komu:
                duzi.add(komu.lower())
    except OSError:
        return set()
    return duzi


def kogo_juz_subskrybujemy() -> set[str]:
    """Uchwyty, na ktore subskrypcja NIE MA JUZ CO wysylac. Z dziennika, bez sieci.

    ## Co to kosztowalo

    `subskrybuj` nie sprawdzalo niczego. Zmierzone 1 wrzesnia 2026 na
    produkcyjnym dzienniku: 18 prob subskrypcji, 6 w kosz. Jedna z nich to
    `theweeklyscrapbook` — konto zasubskrybowane 16 sierpnia, na ktore agent
    wszedl ponownie 25 sierpnia i zapisal porazke „nie ma przycisku
    subskrypcja". Przycisku nie bylo, bo mowil juz „Subscribed".

    ## Dwa rodzaje wpisow i dlaczego oba znacza to samo dla planu dnia

    * `udane=True` — subskrypcja weszla. Druga jest bezcelowa.
    * `udane=False` z powodem „nie ma przycisku subskrypcja" — profil
      ODPOWIEDZIAL, tylko nie tym, czego chcielismy. Tak wyglada i konto juz
      zasubskrybowane (`theweeklyscrapbook`), i publikacja bez substackowego
      przycisku (`newyorker`, `post`). W obu przypadkach kolejne wejscie da
      dokladnie ten sam wynik.

    POWODOW INNYCH NIE BIERZEMY, i to jest cala ostroznosc tej funkcji.
    Timeout, padnieta sesja albo zamkniety Chrome to awaria PO NASZEJ STRONIE
    — „nie wiem" nie jest dowodem i nie moze skreslac konta na zawsze. To ta
    sama zasada, ktora `browser.dopisz_wynik` nazywa `o_hoscie`.

    NAPIS JEST WSPOLNY Z `browser._klik_na_profilu` I NIKT TEGO NIE PILNUJE.
    Tam powstaje `f"nie ma przycisku {rodzaj} u {handle}"`, tu go czytamy.
    Rozjechanie sie tych dwoch miejsc wylaczy odsiew po cichu — dokladnie tak,
    jak `browser.POWOD_HOST_NIE_POKAZUJE` musial stac sie stala. Docelowo ten
    napis ma tam zostac stala i byc importowany; do tego czasu pilnuje go test.
    """
    import json as _json

    import browser

    zamkniete: set[str] = set()
    try:
        if not browser.DZIENNIK.exists():
            return zamkniete
        for linia in browser.DZIENNIK.read_text(encoding="utf-8").splitlines():
            linia = linia.strip()
            if not linia:
                continue
            try:
                wpis = _json.loads(linia)
            except ValueError:
                continue
            if not isinstance(wpis, dict) or wpis.get("rodzaj") != "subskrypcja":
                continue
            komu = str(wpis.get("komu") or "").strip().lstrip("@")
            if not komu:
                continue
            if wpis.get("udane"):
                zamkniete.add(komu)
            elif str(wpis.get("powod") or "").startswith(
                    "nie ma przycisku subskrypcja"):
                zamkniete.add(komu)
    except OSError:
        pass                      # brak dziennika to pusta wiedza, nie awaria
    return zamkniete


def czy_juz_subskrybujemy(host: str, zamkniete: set[str],
                          pamiec: dict | None = None) -> bool:
    """Czy ten HOST wskazuje konto, na ktore nie ma juz po co wchodzic.

    Tanie sito PRZED `browser.uchwyt_publikacji`, ktore dla wlasnej domeny
    kosztuje osobna sesje przegladarki i zapytanie do API. Dla adresow
    w domenie Substacka jest dokladne, bo `uchwyt_publikacji` wyprowadza uchwyt
    ta sama regula (`host.split(".")[0]`), wiec porownujemy uchwyt z uchwytem.

    Dla wlasnej domeny probujemy jeszcze mapy `host->uchwyt` z pamieci
    obserwowanych — to ten sam plik, ktory odsiewa obserwacje, i jedyne
    miejsce, gdzie `www.malone.news` laczy sie z `rwmalonemd`. Gdy mapy nie ma,
    oddajemy False i sprawdzamy jeszcze raz PO rozwiazaniu uchwytu; kosztuje to
    zapytanie, ale nie kosztuje slotu.
    """
    host = str(host or "").strip().lower().rstrip("/")
    if not host:
        return False
    # `@uchwyt` (nowi kandydaci bez wczesniejszego kontaktu, 4.10.2026): uchwyt
    # juz mamy, wiec porownujemy go wprost — inaczej zasubskrybowany kandydat
    # przeszedlby sito i zjadl miejsce w oknie ogladania.
    if host.startswith("@"):
        return host[1:] in zamkniete
    if host.endswith(".substack.com"):
        if host.split(".")[0] in zamkniete:
            return True
    uchwyt = (pamiec or {}).get("hosty", {}).get(host)
    return bool(uchwyt and uchwyt in zamkniete)


def dzien(conn, run_id: int, wyslij: bool, poza_oknem: bool = False) -> int:
    """Jeden dzień pracy konta: notki, komentarze, odpowiedzi, polubienia.

    Rutyna, której do tej pory nie było — każda zdolność działała osobno, a nic
    ich nie spinało. Trzy zasady, wszystkie z rzeczy, które nas już kosztowały:

    1. KAŻDY BLOK OSOBNO. Padnięte komentarze nie zabierają ze sobą notek.
       Dzień częściowo udany jest znacznie lepszy od dnia przerwanego w połowie.
    2. ODPOWIEDZI POZA LIMITEM. U siebie jesteśmy gospodarzem; pytanie bez
       odpowiedzi pod własnym tekstem szkodzi bardziej niż komentarz za dużo.
    3. NIC NIE WYCHODZI BEZ `--wyslij`. Domyślnie agent pokazuje, co by zrobił.
    """
    import time

    import alarm
    import browser
    import kanal

    global _KONIEC_CZASU
    _KONIEC_CZASU = time.time() + max(
        60, config.LIMIT_CZASU_PRZEBIEGU_S - config.ZAPAS_CZASU_S)

    budzet = stages.budzet_dnia(conn)

    # NOWE MODELE, RAZ NA DOBE. Przed etapami, zeby zamiana dzialala juz w tym
    # przebiegu. 10 wrzesnia 2026 DeepSeek podmienil model pod nasza nazwa
    # i trzy dni nikt tego nie widzial — patrz `nowe_modele.py`.
    #
    # Nie zatrzymuje dnia: sprawdzenie modeli nie jest warunkiem publikacji.
    # Budzetu tez nie omija — kazda platna proba idzie przez `llm._preflight`
    # i przy wyczerpanym suficie zostaje pominieta, a nie oplacona.
    try:
        import nowe_modele
        nowe_modele.sprawdz(conn=conn, run_id=run_id)
    except Exception as exc:
        print("  [nowe modele] sprawdzenie nieudane (%s: %s) — zostaja obecne modele"
              % (type(exc).__name__, str(exc)[:160]), flush=True)

    # ILE JUZ DZIS POSZLO — pytamy Substacka, nie wlasnej ksiegowosci.
    # Wlasciciel zauwazyl, ze dwie notki wyszly trzy minuty po sobie: caly
    # dzienny przydzial szedl w jednym ciagu, bo przebieg robil wszystko naraz.
    # Teraz zegar odpala agenta KILKA RAZY DZIENNIE, a kazdy przebieg dobiera
    # tylko brakujaca czesc — dzieki temu notki rozkladaja sie na godziny,
    # a nie na minuty.
    juz = browser.ile_dzis_wystawione()
    # OBSERWACJE I SUBSKRYPCJE TEZ, i to jest naprawa z 20 sierpnia. Bloki 3c
    # i 3d braly `budzet["follow"]` oraz `budzet["subskrypcje"]` — czyli PELNY
    # dzienny przydzial — w KAZDYM z trzech przebiegow. Realny wolumen wychodzil
    # okolo trzykrotnosci konfiguracji: ~60-70 obserwacji miesiecznie zamiast
    # 20-30 i ~27 subskrypcji zamiast 6-12. Kazda subskrypcja to poczta do
    # skrzynki wlasciciela, wiec to nie byla pomylka kosmetyczna.
    zostalo = {k: max(0, budzet[k] - juz.get(k, 0))
               for k in ("notki", "komentarze", "lajki", "restacki",
                         "follow", "subskrypcje")}

    # CICHY DZIEN. Wyciszamy to, co NADAJEMY — notki i restacki. Komentarze,
    # polubienia i obserwacje zostaja, bo to jest czytanie cudzych rzeczy,
    # a nie nadawanie wlasnych. Odpowiedzi zostaja tym bardziej: nieodpisanie
    # komus, kto sie do nas odezwal, nie jest cisza tylko lekcewazeniem.
    if config.cichy_dzien():
        print("   >> CICHY DZIEN — nie nadajemy wlasnych tresci. Rozmowa idzie"
              " normalnie: odpowiedzi, komentarze i czytanie bez zmian.",
              flush=True)
        for _poz in config.CICHY_DZIEN_WYCISZA:
            zostalo[_poz] = 0
    # Reszte dzielimy przez przebiegi, ktore JESZCZE dzis beda — nie przez
    # wszystkie. Dzielenie przez wszystkie systematycznie zaniza: przy budzecie
    # 16 komentarzy trzy przebiegi braly 5, 4 i 2, czyli 11 zamiast 16. Przez
    # pozostale wychodzi 5, 6 i 5. Ostatni przebieg dnia dzieli przez jeden,
    # wiec dobiera cala reszte i norma sie domyka.
    zostalo_przebiegow = ile_przebiegow_zostalo(conn)
    # `max(1, ...)` ISTNIEJE PO TO, zeby budzet mniejszy niz liczba przebiegow
    # nie zaokraglal sie do zera i nie przepadal — ale NIE MOZE przekroczyc
    # tego, co zostalo. Przy budzecie 1 i piatce przebiegow dawalo to jedna
    # sztuke w KAZDYM z nich, czyli pieciokrotnosc planu.
    #
    # Wlasciwa naprawa siedzi w `browser.z_dziennika_dzis`, ktory nie liczyl
    # subskrypcji ani obserwacji, wiec `zostalo` nigdy nie malalo. To tutaj to
    # druga linia obrony: gdyby ktores dzialanie znowu wypadlo z licznika,
    # przekroczenie zatrzyma sie na jednej sztuce zamiast rosnac z kazdym
    # przebiegiem.
    na_teraz = {k: min(v, max(1, round(v / zostalo_przebiegow))) if v else 0
                for k, v in zostalo.items()}
    # Obietnica przyciete do zegara. Notki maja pierwszenstwo, ale nie caly przebieg.
    # NADRABIANIE STRACONEGO PRZEBIEGU — wlacza sie samo i tylko gdy trzeba.
    #
    # Sufit notek na przebieg jest CZASOWY, nie budzetowy, wiec przy pieciu
    # przebiegach po dwie notki doba daje dokladnie dziesiec — plan co do
    # jednej i zero zapasu. Stracony przebieg zabieral dwie notki NA STALE:
    # `na_teraz` rosl, ale `zmiesci_sie` scinal go z powrotem do dwoch, bo
    # przycinal go zegar. Doba konczyla sie na osmiu i zaden licznik nie
    # nazywal tego porazka, bo przydzial byl „wykonany".
    #
    # Warunek jest arytmetyczny, nie uznaniowy: jesli tego, co zostalo, nie da
    # sie rozlozyc po dwie na kazdy pozostaly przebieg, to ten przebieg musi
    # wziac trzy. Przy zdrowej dobie nie jest spelniony ani razu.
    _ile_zwykle = ile_notek_na_przebieg()
    _nadrabiamy = (zostalo["notki"] > _ile_zwykle * zostalo_przebiegow)
    stages.NADRABIANE = {"notka"} if _nadrabiamy else set()
    if _nadrabiamy:
        print("   [nadrabianie] zostalo %d notek na %d przebiegow, a zwykly"
              " sufit to %d na przebieg — biore wiecej i skracam przerwe"
              % (zostalo["notki"], zostalo_przebiegow, _ile_zwykle), flush=True)
    na_teraz["notki"] = zmiesci_sie(
        "notka", na_teraz["notki"],
        config.UDZIAL_CZASU_NA_NOTKI_NADRABIANIE if _nadrabiamy
        else config.UDZIAL_CZASU_NA_NOTKI)
    na_teraz["komentarze"] = zmiesci_sie("komentarz", na_teraz["komentarze"])
    # E14 — ile miejsc idzie pod artykuly, a ile pod notki (`przydzial_komentarzy`).
    przydzial = przydzial_komentarzy(na_teraz["komentarze"], run_id)
    # LIMIT U JEDNEGO AUTORA (1.10.2026) — jeden licznik na przebieg, wspolny dla
    # komentarzy pod artykulami, pod notkami i restackow (`kanal.LimitAutorow`).
    limit_autorow = _limit_autorow(kanal)
    if przydzial["e14"]:
        print("   [E14 cel komentarza] pod artykulami %d, pod notkami %d"
              % (przydzial["artykuly"], przydzial["notki"]), flush=True)
    print(f"   dzis juz: notki={juz.get('notki', 0)} "
          f"komentarze={juz.get('komentarze', 0)} lajki={juz.get('lajki', 0)}   "
          f"przebiegow zostalo: {zostalo_przebiegow}   "
          f"w tym przebiegu: notki={na_teraz['notki']} "
          f"komentarze={na_teraz['komentarze']} lajki={na_teraz['lajki']}",
          flush=True)
    zrobione = {"notki": 0, "komentarze": 0, "odpowiedzi": 0, "polubienia": 0,
                "restacki": 0}
    # Czy dany rodzaj dzialania juz w tym przebiegu wyszedl. Wspolne dla
    # wszystkich blokow, bo profil widzi jeden ciag zdarzen, nie nasze bloki:
    # komentarz tuz po obserwacji to dla Substacka dwa dzialania pod rzad.
    rytm_stanu: dict[str, bool] = {}
    # Hamulec liczy porazki OD POCZATKU BLOKU — patrz `_pod_rzad_w_bloku`.
    # Bazy sa wiec wazne tylko w obrebie jednego przebiegu i musza zniknac
    # razem z nim. Testy wolaja `dzien()` wiecej niz raz w jednym procesie,
    # a stara baza przeniosla by hamulec na nastepne wywolanie.
    _BAZA_HAMULCA.clear()

    # OKNO PUBLIKACJI liczone w strefie CZYTELNIKOW. Poza nim agent nie milczy
    # calkiem — polubienia i odpowiedzi zostaja, bo czytanie o polnocy jest
    # ludzkie, a odpowiedz gospodarza nie moze czekac do rana. Nie wychodza za to
    # NOWE tresci, ktore konkuruja o miejsce w kanale.
    wolno, powod = config.pora_na_publikacje()
    if poza_oknem and not wolno:
        # GLOSNO, bo to jest odstepstwo od reguly, a nie jej brak.
        print("   okno publikacji: POMINIETE recznie (--poza-oknem) — %s"
              % powod, flush=True)
        wolno = True
    else:
        print(f"   okno publikacji: {'TAK' if wolno else 'NIE'} — {powod}",
              flush=True)
    if not wolno:
        # OKNO WYCISZA NOTKI, NIE KOMENTARZE — poprawka z 31 sierpnia 2026.
        #
        # Uzasadnienie okna brzmi: „nowe tresci konkuruja o miejsce w kanale,
        # a tekst wrzucony, gdy publicznosc spi, traci pierwsze godziny
        # widocznosci". To jest prawda o NOTCE — naszej wlasnej tresci na
        # naszym profilu.
        #
        # Komentarz stoi pod CUDZYM tekstem. Jego widocznosc zalezy od ruchu
        # na TAMTYM poscie, na ktory nasza pora dnia nie ma wplywu; a autor,
        # do ktorego piszemy, moze byc w zupelnie innej strefie. Rozszerzenie
        # reguly na komentarze bylo wiec siegnieciem poza jej wlasne
        # uzasadnienie.
        #
        # Koszt byl policzalny: 17:00 UTC to 13:00 ET, wiec ten przebieg
        # wyciszal sie CODZIENNIE. 31 sierpnia znalazl dziewiec celow wartych
        # komentarza i nie wystawil zadnego.
        na_teraz["notki"] = 0
        print("   (komentarze IDA — okno dotyczy naszych tresci, nie cudzych"
              " watkow)", flush=True)
    # E16 — PORA NOTKI, patrz `notki_w_porze`.
    _w_porze = notki_w_porze(na_teraz["notki"], zostalo_przebiegow)
    if _w_porze != na_teraz["notki"]:
        print("   [E16 pora notki] dzien wieczorny — przebieg %d z %d bez notek"
              % (config.PRZEBIEGOW_DZIENNIE - zostalo_przebiegow + 1,
                 config.PRZEBIEGOW_DZIENNIE), flush=True)
        na_teraz["notki"] = _w_porze

    def blok(nazwa: str, robota) -> None:
        try:
            robota()
        except PRZERYWAJA as exc:
            # DZIEWIEC BLOKOW, JEDNO KONTO. Ta oslona ma izolowac awarie
            # JEDNEGO bloku od osmiu pozostalych — i to jest sluszne przy
            # padnietej przegladarce albo zlym JSON-ie. Przy wyczerpanym
            # budzecie i przy `KILL_SWITCH=true` izolowac nie ma czego: kazdy
            # nastepny platny blok wywroci sie na tym samym bledzie, a
            # `dzien()` mimo to dochodzil do konca i `main` zamykal przebieg
            # jako DONE.
            #
            # DLACZEGO TO NIE JEST TYLKO KOSMETYKA. `ile_przebiegow_zostalo`
            # liczy przebiegi `stage='dzien' AND status='DONE'` i odejmuje je
            # od `PRZEBIEGOW_DZIENNIE`. Przebieg, w ktorym nie poszlo NIC,
            # zjadal wiec jedno z trzech miejsc w dniu i wygladal w bazie jak
            # dzien odrobiony — zapis, ktory potem uchodzi za pomiar.
            #
            # `main` ma nad tym `except BaseException` (patrz `--dzien`), ktore
            # zamyka przebieg jako FAILED z nazwa wyjatku w notatce i podnosi
            # go dalej — czyli dokladnie ta sciezka, ktora `alarm.py` czyta.
            print(f"  [{nazwa}] PRZERWANE: {type(exc).__name__}: {exc}"[:200],
                  flush=True)
            print("  (to nie jest awaria bloku, tylko stan konta — konczę "
                  "dzień zamiast dobijać się do wyczerpanego budżetu)",
                  flush=True)
            raise
        except Exception as exc:
            print(f"  [{nazwa}] blok padł: {type(exc).__name__}: {exc}"[:160],
                  flush=True)
            traceback.print_exc()

    # --- 1. odpowiedzi pod własnymi treściami: pierwsze i bez limitu ----------
    def odpowiedzi() -> None:
        # Pod notkami I pod artykułami. Kanał profilu pokazuje tylko notki, więc
        # bez drugiego pytania czytelnik mógłby zadać pytanie pod tekstem
        # i nie doczekać się odpowiedzi.
        # Trzy zrodla, bo rozmowa toczy sie w trzech miejscach. Trzeciego —
        # odpowiedzi na NASZE komentarze u obcych — agent nie widzial wcale
        # i takiej odpowiedzi nie podjalby nigdy, nie „pozniej".
        # Najpierw dopisujemy, co wynikło z tego, co juz zrobilismy — bez tego
        # dziennik mowi tylko, co wystawilismy, a nie czy ktokolwiek zauwazyl.
        browser.dopisz_skutki()
        # A TERAZ ILE TO KOSZTOWALO I CO PRZYNIOSLO. `dopisz_skutki` mowi, ze
        # ktos zareagowal; statystyki mowia, ILU LUDZI W OGOLE ZOBACZYLO wpis i
        # ilu z nich z niego zostalo — subskrybenci i obserwujacy przypisani do
        # KONKRETNEJ notki. Bez tego nie da sie odroznic notki, ktora nikogo nie
        # obeszla, od notki, ktorej nikt nie zobaczyl, a to sa dwie zupelnie
        # rozne wady i leczy sie je czym innym.
        #
        # Wolamy TU, bo i tak otwieramy przegladarke na skutki, a statystyki
        # odswiezaja sie raz na godzine — czesciej i tak nie ma po co.
        try:
            browser.statystyki_pozycji()
        except Exception as exc:
            # Pomiar NIGDY nie zabija przebiegu. Wpis, ktorego nie zmierzylismy,
            # kosztuje nas wiedze; przebieg, ktory sie wywalil na pomiarze,
            # kosztuje caly dzien publikacji.
            print("  (statystyk nie zebralem: %s)" % type(exc).__name__, flush=True)
        czekaja = (browser.nieodpowiedziane()
                   + browser.komentarze_pod_artykulami()
                   + browser.odpowiedzi_na_nasze_komentarze())
        # TA SAMA ODPOWIEDZ MOZE PRZYJSC DWIEMA DROGAMI (od 31.10.2026
        # `odpowiedzi_na_nasze_komentarze` bierze tez `note_reply`): odsiew po
        # numerze ich odpowiedzi, kolejnosc zrodel rozstrzyga, ktora zostaje.
        czekaja = bez_powtorzonych_odpowiedzi(czekaja)
        if not czekaja:
            return
        # PYTANIA CZYTELNIKOW DO PULI TEMATOW. Zbieramy tutaj, bo tutaj i tak
        # trzymamy w reku wszystko, co do nas przyszlo — a w przebiegu artykulu
        # kazde dodatkowe otwarcie sesji to koszt i ryzyko. Pytanie, ktore ktos
        # zadal, a na ktore nikt nie odpowiedzial, jest najlepszym zrodlem
        # tematow, jakie ma kazda publikacja; dotad wyrzucalismy je co dzien.
        try:
            stages.zbierz_pytania(czekaja)
        except Exception as exc:
            print(f"  (nie zebralem pytan: {type(exc).__name__})", flush=True)
        # ODPOWIEDZ POD ARTYKULEM, KTORA DWA RAZY NIE WYSZLA, NIE WRACA
        # (20.10.2026). Komentarz czeka, dopoki nie ma pod nim naszej odpowiedzi,
        # wiec porazka wracala w KAZDYM przebiegu: od 18.10 dziewiec prob, kazda
        # z wywolaniem modelu i przerwa rytmu 5-15 min. Sito stoi PRZED wyborem
        # i pisaniem — zablokowany komentarz nie kosztuje nic.
        czekaja = [c for c in czekaja if not odpowiedz_zablokowana(c) and not _persona_pomija(c.get("tekst"), rodzaj="odpowiedz", conn=conn, run_id=run_id)]
        if not czekaja:
            return
        # Przy dwóch odpowiada się obu. Przy dwustu odpowiedź pod każdym wygląda
        # jak maszyna, więc powyżej progu agent wybiera — z pierwszeństwem dla
        # niezgody, bo nieodpowiedziany zarzut zostaje ostatnim słowem.
        czekaja = stages.wybierz_do_odpowiedzi(conn, run_id, czekaja)
        for c in czekaja:
            if not zostal_czas("odpowiedzi"):
                return
            # E21 — PAMIEC ROZMOWCY (`pamiec_do_celu`), ramie po numerze
            # komentarza, na ktory odpisujemy.
            e21 = pamiec_do_celu(c.get("uchwyt"), c.get("id") or c.get("pod_id") or "")
            out = stages.reply_to(
                conn, run_id,
                {"under": c.get("kontekst") or "our own note",
                 "author": c["autor"], "text": c["tekst"], "pamiec": e21["tekst"]},
                {"our_note": c["pod_czym"]})
            kandydaci = [k for k in out["candidates"] if k.get("reply")]
            if not kandydaci:
                continue
            tekst = kandydaci[0]["reply"]
            if wyslij:
                # Pod artykulem odpowiada sie inaczej niz pod notka — inny
                # edytor i inny adres. Na razie obslugujemy notki; komentarze
                # pod artykulami trafiaja do logu, zeby nie ginely.
                # Dwa różne mechanizmy, bo Substack ma je różne: pod notką wątek
                # jest płaski i odpowiada się w polu pod całą notką, pod
                # artykułem każdy komentarz ma własny przycisk odpowiedzi —
                # i tylko wtedy rozmówca dostaje powiadomienie.
                if not rytm("odpowiedz", "odpowiedzi", rytm_stanu):
                    return
                if c.get("gdzie") == "artykul":
                    # Numer komentarza do dziennika — po nim liczy sie limit
                    # prob (`odpowiedz_zablokowana`).
                    wynik = browser.wystaw_odpowiedz_pod_artykulem(
                        c.get("url") or "", c.get("autor") or "", tekst,
                        wyslij=True,
                        kontekst={**ramiona_odpowiedzi(c, e21),
                                  **({"komentarz_id": c["id"]} if c.get("id") else {})})
                else:
                    wynik = browser.wystaw_odpowiedz(
                        c["pod_id"], tekst, wyslij=True,
                        kontekst={**({"komu": str(c["uchwyt"])[:60]}
                                     if c.get("uchwyt") else {}),
                                  **ramiona_odpowiedzi(c, e21)})
                # Rytm odmierza sie NIEZALEZNIE od wyniku: przegladarka byla
                # otwarta, watek wczytany, tekst wpisany.
                rytm_stanu["odpowiedz"] = True
                # DOMKNIECIE POPRAWKI Z 1 WRZESNIA. Bloki `komentarze()`
                # i `dyskusje()` dostaly ten warunek, a ten — dwa bloki wyzej
                # i z ta sama wada — nie. Wynik obu funkcji byl tu IGNOROWANY,
                # wiec `zrobione["odpowiedzi"]` roslo takze po odpowiedzi,
                # ktorej Substack nie pokazuje. To ta sama rozbieznosc miedzy
                # podsumowaniem przebiegu a pomiarem z dziennika, dla ktorej
                # cala ta poprawka powstala: `wyslane` ustawia
                # `potwierdz_odpowiedz`/`potwierdz_komentarz`, czyli pytanie do
                # Substacka, i to samo `wyslane` decyduje o polu `udane`
                # w dzienniku. Mierzone 30 sierpnia: 7 nieudanych odpowiedzi
                # na 47 prob — 15 procent zawyzenia tego licznika.
                #
                # POMINIECIE TEZ NIE LICZY SIE DO DNIA, tak jak przy
                # komentarzu: `wystaw_odpowiedz` oddaje wtedy `wyslane=True`,
                # choc nic nie wyszlo, a `potwierdz_odpowiedz` moze tak
                # odpowiedziec takze przy awarii odczytu.
                if wynik.get("pominiete") or not wynik.get("wyslane"):
                    continue
            zrobione["odpowiedzi"] += 1

    # --- 2. notki: pięć dziennie, każda z innego faktu ------------------------
    def notki() -> None:
        if not na_teraz["notki"]:
            print("  dzienny przydzial notek juz wyczerpany", flush=True)
            return
        # Losowa zwloka PRZED pierwsza notka. Bez niej pierwsza notka
        # wychodzila zawsze kilka minut po starcie zegara, wiec piec razy
        # dziennie o tej samej porze co do kwadransa. Godziny zostaja te,
        # ktore wybralismy; przewidywalne przestaja byc minuty.
        if wyslij:
            import random as _r
            ile = _r.uniform(*config.ZWLOKA_PRZED_NOTKAMI)
            # NAPRAWA SIOSTRZANA DO dfc1e95a. Tamta zamknela sen MIEDZY notkami
            # (rytm() pyta zegar przed kazda przerwa) — ten sen, PRZED PIERWSZA
            # notka, mial dokladnie ta sama dziure i zabil jedyna zaplanowana
            # notke przebiegu z 19.08: proces zginal 14,5 min w 34-minutowa
            # zwloke. Zwloka jest ozdobna; notki nie sa. Gdy oba naraz sie
            # nie miesca, zwloke pomijamy i piszemy od razu.
            #
            # Stalo tu „chowa, ze przebiegi startuja o stalych minutach" — a to
            # nieprawda: `systemd/nia-agent.timer` ma `RandomizedDelaySec=1500`,
            # wiec kazdy z pieciu startow jest juz rozmyty po 25-minutowym oknie,
            # ZANIM kod dojdzie do tej zwloki. Zwloka odsuwa PIERWSZA NOTKE od
            # startu przebiegu, a nie start przebiegu od zegara.
            if zostal_czas("zwloke przed notkami", ile):
                print(f"  (zwloka {ile / 60:.0f} min przed pierwsza notka)",
                      flush=True)
                time.sleep(ile)
        # FAKTY NOTEK, KTORE NIE WYSZLY, WRACAJA DO PULI.
        #
        # `wez_kandydatow` odhacza CALA wyjeta osemke przy wyjmowaniu, a
        # `stages.notki_dnia` oddaje na koncu tylko NIETKNIETY zapas. Fakt
        # zdjety przez `wybierz_material` pod notke, ktora potem nie wyszla,
        # nie byl ani wydany, ani zwrocony — przepadal na zawsze.
        #
        # ZMIERZONE NA PRODUKCJI, 14 dni: 50 notek napisanych, 40 wystawionych.
        # SZESC straconych, w pieciu przebiegach (102, 104, 105, 129, 139),
        # dwoma mechanizmami widocznymi w dzienniku:
        #   104 — notka odrzucona za adres www w tresci, bez proby zastepczej;
        #   139 — napisane TRZY notki z gory, wydana jedna, potem „czas
        #         przebiegu wyczerpany"; dwie oplacone notki i dwa fakty
        #         przepadly razem.
        #
        # ZASADA „WOLIMY STRACIC NIZ WYSTAWIC DWA RAZY" ZOSTAJE NIETKNIETA.
        # Dotyczy faktu, ktory JUZ POSZEDL w swiat — takiego blokuje
        # `zapisz_zuzyte` i pamiec notek. Fakt nigdy nieopublikowany nie ma
        # jak sie zdublowac.
        #
        # `break` ZAMIAST `return`: petla jest ostatnia instrukcja `notki()`,
        # wiec jedno znaczy dokladnie to samo co drugie — ale po `break` kod
        # ponizej sie wykona i fakty wroca. `return` z tej petli gubil ich
        # najwiecej, bo tak wychodzi sie przy koncu czasu.
        niewydane: list[dict] = []
        for n in stages.notki_dnia(conn, run_id, ile=na_teraz["notki"],
                                   od=juz.get("notki", 0)):
            if not zostal_czas("notki"):
                if n.get("fakt_wpis"):
                    niewydane.append(n["fakt_wpis"])
                break
            # DRUGA BRAMKA NA DLUGOSC, ZDJETA 9 WRZESNIA 2026. Stalo tu
            # `and k.get("length_ok")` — czyli notka za dluga odpadala TU
            # jeszcze raz, po tym jak odpadla juz w `stages.note`. Kandydat
            # jest jeden, wiec kazde z tych dwoch miejsc samo wystarczalo,
            # zeby przebieg skonczyl sie cisza; 11:21 tego dnia skonczyl sie
            # nia przy notce o osiem slow za dlugiej.
            #
            # Dlugosc jest teraz naprawiana (`stages.dopasuj_dlugosc`), a gdy
            # sie nie da — notka wychodzi za dluga i log to mowi.
            # `safe_to_post` ZOSTAJE: to zapora czystosci, nie miara stylu.
            gotowe = [k for k in n["candidates"] if k.get("safe_to_post")]
            if not gotowe:
                # Notka promujaca nie ma wlasnych faktow — streszcza artykul.
                # Gdy odpadla na sprawdzeniu, zakwestionowany jest ARTYKUL, i
                # trzeba to zapamietac: inaczej jutrzejszy przebieg napisze o
                # tym samym inaczej i pojdzie po nowe losowanie. Dokladnie to
                # sie stalo 25/26 sierpnia — szczegoly w `zakwestionuj_promocje`.
                if n.get("promocja_url"):
                    powod = ""
                    for k in n["candidates"]:
                        powod = str((k.get("weryfikacja") or {}).get("verdict") or "")
                        if powod:
                            break
                    stages.zakwestionuj_promocje(n["promocja_url"], powod)
                # Tu ladowal przebieg 104: notka napisana, odrzucona za adres
                # www w tresci, zadnego kandydata `safe_to_post` — i fakt
                # zostawal odhaczony mimo ze nikt go nie zobaczyl.
                if n.get("fakt_wpis"):
                    niewydane.append(n["fakt_wpis"])
                continue
            if wyslij:
                if not rytm("notka", "notki", rytm_stanu):
                    if n.get("fakt_wpis"):
                        niewydane.append(n["fakt_wpis"])
                    break
                wynik = browser.wystaw_notke(gotowe[0]["note"].strip(), wyslij=True,
                                             typ=n.get("type", ""),
                                             forma=n.get("forma", ""),
                                             # KTORY PISARZ — do dziennika, bo
                                             # tam stoja wyniki. Bez tego pola
                                             # koszt obu modeli znamy z `calls`,
                                             # a SKUTKU nie porownamy nigdy.
                                             model=gotowe[0].get("model", ""),
                                             # RANGA FAKTU — zeby dalo sie
                                             # policzyc, czy ocena banku
                                             # cokolwiek przewiduje. Bez tego
                                             # trzeba parowac notke z faktem po
                                             # nakladaniu sie slow, co dalo 14
                                             # par z 46 notek.
                                             fakt_ranga=n.get("fakt_ranga"),
                                             # ODCISK FAKTU — patrz
                                             # `stages.oznacz_uzyty`. Zapisany
                                             # po OBU stronach, zeby dalo sie
                                             # policzyc, ktory wpis banku stal
                                             # sie tekstem, bez parowania po
                                             # nakladaniu sie slow.
                                             fakt_klucz=stages._klucz_faktu(
                                                 stages.tekst_faktu(
                                                     n.get("fakt"))),
                                             # PUNKT STYKU FAKTU (E6) — odbior
                                             # liczony per rodzina, patrz
                                             # `stages.co_zadzialalo`.
                                             styk=n.get("styk") or "",
                                             # DATA STRONY ZRODLOWEJ — swiezosc
                                             # notki w dzienniku wprost.
                                             zrodlo_data=str(
                                                 (n.get("fakt_wpis") or {})
                                                 .get("source_date") or "")[:10],
                                             # RADAR, GLEBIA, ZRODLO I KONCOWKA
                                             # (27.09.2026) — karta wynikow liczy
                                             # po nich odbior, patrz `radar.py`,
                                             # `glebia.py`.
                                             # Liczy je `stages.notki_dnia`; tu
                                             # tylko przekazujemy.
                                             pomiar={
                                                 "radar": n.get("radar"),
                                                 "glebia": n.get("glebia"),
                                                 "glebia_odpowiedz":
                                                     n.get("glebia_odpowiedz"),
                                                 "zrodlo_host":
                                                     n.get("zrodlo_host") or "",
                                                 "koncowka_ocena": gotowe[0].get(
                                                     "koncowka_ocena") or "",
                                                 # E18 — czy WYSTAWIONA notka
                                                 # konczy sie pytaniem (w obu
                                                 # ramionach: sprawdzenie, ze
                                                 # zmiana naprawde zaszla)
                                                 "konczy_pytaniem": gotowe[0].get(
                                                     "konczy_pytaniem"),
                                                 # przeslanie ze sledztwa
                                                 "przeslanie_id":
                                                     n.get("przeslanie_id"),
                                                 # kat serii (fala 1, 25.10.2026): rodzaj,
                                                 # lead, kierunek, os, wariant gated/W, k/n,
                                                 # poziom, pisarz — pomiar serii (spec §7)
                                                 "kat_serii": n.get("kat_serii"),
                                                 # rodzaj niesztandarowego wniosku
                                                 "wniosek": n.get("wniosek") or "",
                                                 # wersja kodu i ramiona
                                                 # eksperymentow przeplatanych
                                                 "wersja": n.get("wersja") or "",
                                                 "eksperymenty":
                                                     n.get("eksperymenty") or {},
                                                 # CO ZROBILO Z TEKSTEM SPRAWDZENIE FAKTOW
                                                 # (27.10.2026) — statystyki `co_dziala.py`.
                                                 "fc": stages.skrot_weryfikacji(gotowe[0]),
                                             })
                # Fakt odhaczamy DOPIERO po potwierdzonej publikacji. Wczesniej
                # znikal juz przy znalezieniu, wiec przepadal takze wtedy, gdy
                # notka nie poszla albo gdy przebieg byl tylko sprawdzeniem.
                # PUBLIKACJA SIE NIE UDALA — fakt wraca. Bez tego tekst byl
                # zaplacony, notka nie poszla, a material znikal z puli.
                if not wynik.get("wyslane") and n.get("fakt_wpis"):
                    niewydane.append(n["fakt_wpis"])
                # CZESC SERII ODHACZAMY DOPIERO PO POTWIERDZONEJ PUBLIKACJI —
                # z tego samego powodu, co fakt i dzien promocji. `seria.py`
                # celowo nie zapisuje nic przy pisaniu: gdyby zapisywala,
                # nieudana publikacja zjadlaby czesc i czytelnik dostalby
                # czesci 1, 2 i 4, a stan mowilby, ze seria poszla cala.
                if wynik.get("wyslane") and n.get("seria_czesc"):
                    seria.zapisz_czesc(
                        str(n.get("seria_temat") or ""),
                        int(n["seria_czesc"]),
                        wynik.get("id"),
                        # OTWARCIE I FAKT ZAPISUJEMY PO TO, zeby nastepna czesc
                        # dostala je w prompcie i nie powtorzyla ani pierwszego
                        # zdania, ani dowodu.
                        otwarcie=(gotowe[0].get("note") or "").strip()[:160],
                        fakt=stages.tekst_faktu(n.get("fakt")) or "")
                if wynik.get("wyslane") and n.get("fakt"):
                    stages.zapisz_zuzyte([n["fakt"]])
                    # I TO SAMO W INDEKSIE — patrz `stages.oznacz_uzyty`.
                    # `zapisz_zuzyte` dopisuje do `zuzyte_fakty.json`, ktorego
                    # `wez_kandydatow` NIE CZYTA. Bez tej linii opublikowany
                    # fakt zostawal w indeksie jako „nowy" i mogl wyjsc drugi
                    # raz nastepnego dnia.
                    stages.oznacz_uzyty(n["fakt"], wynik.get("id"))
                # Dzien promocji artykulu tez odhaczamy dopiero po publikacji —
                # inaczej artykul dostawal mniej niz piec notek promujacych,
                # a nikt by tego nie zauwazyl.
                if wynik.get("wyslane") and n.get("promocja_url"):
                    # Tresc idzie razem z odhaczeniem, zeby jutrzejsza notka
                    # promujaca wiedziala, czego juz nie powtarzac.
                    stages.odhacz_promocje(
                        n["promocja_url"],
                        (gotowe[0].get("note") or "").strip())
                rytm_stanu["notka"] = True
            else:
                # PRZEBIEG NA SUCHO MA POKAZAC, CO NAPISAL.
                #
                # Bez tego `else` gotowa notka nie trafiala NIGDZIE: blok
                # publikacji jest pomijany, a `notki_dnia` wypisuje tylko
                # pierwsze 78 znakow przy pomiarze dlugosci. Przebieg bez
                # --wyslij produkowal wiec teksty, ktorych nikt nie widzial —
                # czyli tryb do ogladania nie pokazywal niczego do ogladania.
                # Znalezione 4 wrzesnia 2026 przy pierwszym uzyciu
                # --poza-oknem, ktore powstalo wlasnie po to, zeby te teksty
                # zobaczyc.
                _t = gotowe[0]["note"].strip()
                print("  --- NA SUCHO, NIE WYSTAWIAM ---", flush=True)
                print("  typ=%s forma=%s slow=%s pisarz=%s"
                      % (n.get("type"), n.get("forma"),
                         gotowe[0].get("words_actual"),
                         gotowe[0].get("model", "")), flush=True)
                for _w in _t.splitlines():
                    print("  | %s" % _w, flush=True)
                for _etykieta, _co in (
                        ("otwiera sporem", gotowe[0].get("otwarcie_sporem")),
                        ("hak bez zaczepu", gotowe[0].get("hak_bez_zaczepu")),
                        ("terminy bez tlumaczenia",
                         ", ".join(gotowe[0].get("zargon") or []))):
                    print("  ^ %-24s %s" % (_etykieta, _co or "czysto"),
                          flush=True)
                # PRZEBIEG NA SUCHO NIE SPALA MATERIALU. Bez tego kazde
                # obejrzenie notek przez `--poza-oknem` zabieralo pule faktow
                # z produkcji — czyli moje wlasne sprawdzanie kosztowalo
                # wieczorne publikacje. To sie juz raz zdarzylo (patrz
                # `NIA_TRYB=test` w `db.tryb_przebiegu`).
                if n.get("fakt_wpis"):
                    niewydane.append(n["fakt_wpis"])
            # Count a new public note only after publication is confirmed.
            # A rejected draft or an already-existing note is not a new post.
            if not wyslij or (wynik.get("wyslane") and not wynik.get("pominiete")):
                zrobione["notki"] += 1

        # ZWROT. Stoi tu, a nie w `finally`, bo z tej petli wychodzi sie juz
        # tylko przez `break` — a `break` prowadzi dokladnie tutaj.
        if niewydane:
            print("  [notki] oddane do puli, bo nie wyszly: %d"
                  % stages.zwroc_kandydatow(niewydane), flush=True)

    # --- 2b. notka z zycia persony (etap 1) -----------------------------------
    # OSOBNY BLOK, NIE DOPISEK ZA PETLA NOTEK (13.11.2026): petla w `notki()` musi zostac ostatnia instrukcja
    # przed zwrotem faktow do puli (`tests/test_fakt_wraca_gdy_notka_nie_wyszla.py`), a wyjatek przerywajacy
    # w pasie z zycia nie moze zgubic zwrotu. Wlasny blok ma tez wlasny slad w logu i wlasna obsluge bledow.
    @stages._na_kanal("notka")
    def zycie() -> None:
        # PAS Z ZYCIA PERSONY (etap 1; `persona.py`): jedna notka na dobe, za flagami `PERSONA` i `PERSONA_ZYCIE` oraz bramka na bio.
        # Poza dzienna norma notek (nie podmienia zadnego slotu); stan zapisujemy dopiero po POTWIERDZONEJ publikacji.
        if not (getattr(config, "PERSONA", False) and getattr(config, "PERSONA_ZYCIE", False) and zostal_czas("notki")):
            return
        try:
            _z = persona.notka_zycia(conn, run_id)
        except stages.PRZERYWAJA:
            raise
        except Exception as exc:                         # noqa: BLE001 — pas z zycia nie moze zatrzymac reszty przebiegu
            print(f"  [persona] notka z zycia nie powstala ({type(exc).__name__})", flush=True)
            _z = None
        if _z:
            if not wyslij:
                print("  --- NA SUCHO, NIE WYSTAWIAM (notka z zycia) ---", flush=True)
                for _w in _z["text"].splitlines():
                    print("  | %s" % _w, flush=True)
                _sp = _z.get("spojnosc")
                print("  [persona] zapis w prompcie: %s notek; spojnosc: %s" % (
                    _z.get("zapisu"), "brak pomiaru" if _sp is None else "%d sprzecznosci, %d nowych szczegolow %s" % (
                        len(_sp["sprzecznosci"]), len(_sp["nowe_szczegoly"]), _sp["sprzecznosci"] or "")), flush=True)
            elif rytm("notka", "notki", rytm_stanu):
                _wz = browser.wystaw_notke(_z["text"], wyslij=True, typ="ZYCIE", forma="ZYCIE", model=_z.get("model", ""),
                                           pomiar={"eksperymenty": {"persona": "on"}, "zasiew": _z.get("zasiew")})
                persona.po_publikacji(_z, _wz, run_id)
                rytm_stanu["notka"] = True

    def repo() -> None:
        # PROMOCJA REPO BADAWCZEGO (11.12.2026, decyzja wlasciciela; `promocja_repo.py`): jedna notka na tydzien ISO,
        # od czwartku 16:00 UTC, poza dzienna norma notek. Najpierw TANIE pytanie „czy nalezna" — `rytm` potrafi
        # odespac 45-90 minut, wiec nie wolno go wolac w tygodniu, w ktorym notka juz wyszla.
        import promocja_repo
        from datetime import datetime as _dt, timezone as _tz
        ok, powod = promocja_repo.nalezna(_dt.now(_tz.utc), promocja_repo.wczytaj_stan())
        if not ok:
            print("  nie teraz: %s" % powod, flush=True)
            return
        if not zostal_czas("notki"):
            return
        if wyslij and not rytm("notka", "notki", rytm_stanu):
            return
        _w = promocja_repo.blok(conn, run_id, wyslij)
        if _w and _w.get("wyslane"):
            rytm_stanu["notka"] = True

    # --- 3. komentarze u innych ----------------------------------------------
    # KANAL NA CALYM BLOKU, NIE NA JEDNYM WYWOLANIU. Znacznik siedzial wczesniej
    # wokol samego `comment_on`, a `wybierz_cele` — ta sama robota, ten sam
    # komentarz, 0,5326 USD tygodnia — zostawala poza nim. `wybierz_cele`
    # i `zweryfikuj` obsluguja OBA rodzaje komentarzy, wiec dekoratora przy
    # sobie miec nie moga: tylko ten blok wie, ze chodzi o artykuly.
    @stages._na_kanal("komentarz@artykul")
    def komentarze() -> None:
        # PRZYDZIAL ZERO ZNACZY: NIE ZACZYNAJ.
        #
        # `na_teraz["komentarze"]` bylo czytane dopiero PO `wybierz_cele` —
        # w petli dobierania i przy `cele[:na_teraz["komentarze"]]`. Przy
        # przydziale zero przebieg budowal pule, uruchamial przegladarke,
        # placil za OCENE CELOW i konczyl na pustym wycinku, nie piszac ani
        # slowa. Zewnetrzna analiza segmentu komentarzy (5 wrzesnia 2026)
        # zmierzyla cztery takie przebiegi.
        #
        # `wybierz_cele` to 0,5326 USD tygodnia, wiec to nie jest grosz — ale
        # wazniejsze, ze przebieg wygladal w logu na pracujacy.
        # Miejsca pod artykulami — `przydzial_komentarzy` (poza E14 to caly
        # `na_teraz["komentarze"]`, jak dotad).
        ile = przydzial["artykuly"]
        if ile <= 0:
            print("  przydzial komentarzy na ten przebieg: 0 — nie oceniam"
                  " celow", flush=True)
            return
        # NOWE KONTA NAJPIERW. Kanal czytelnika pokazuje wylacznie to, co juz
        # znamy — jedenascie publikacji, ktore same z siebie nikogo nowego nie
        # przyprowadza. Wyszukiwarka Substacka oddaje ludzi spoza kregu, i to
        # z zywymi dyskusjami. Kanal zostaje jako uzupelnienie, bo tam sa nasi
        # dotychczasowi rozmowcy.
        # Tylko ARTYKULY. Notki trafialy tu razem z postami i szly sciezka
        # artykulow — a notka nie istnieje pod adresem artykulow, wiec
        # potwierdzenie zawsze padalo. Notki maja wlasny blok nizej.
        pula = [x for x in kanal.szukaj_nowych() + kanal.posty_z_kanalu()
                if x.get("rodzaj") != "notka"]
        widziane, unikalne = set(), []
        for x in pula:
            if x.get("url") and x["url"] not in widziane:
                widziane.add(x["url"])
                unikalne.append(x)

        # PLATNE PUBLIKACJE ODSIEWAMY PRZED OCENA, NIE PO NIEJ.
        #
        # Zmierzone w dzienniku z siedmiu dni: CZTERDZIESCI DWA razy uslyszeliśmy
        # „komentarze tylko dla placacych" — za kazdym razem PO tym, jak model
        # ocenil cel (i wzial za to pieniadze), i po uruchomieniu przegladarki,
        # zeby o to zapytac. W jednym przebiegu z czterech wybranych celow TRZY
        # okazaly sie platne i wyszedl JEDEN komentarz z zaplanowanych trzech.
        #
        # To jest ustawienie publikacji, nie awaria, wiec pamietamy je po
        # pierwszej obserwacji. Udany komentarz kasuje host z listy, wiec
        # zmiana ustawien u wydawcy odblokowuje go sama.
        platne = browser.hosty_tylko_dla_placacych()
        if platne:
            from urllib.parse import urlparse as _urlparse
            przed = len(unikalne)
            unikalne = [x for x in unikalne
                        if _urlparse(x.get("url", "")).netloc.lower()
                        .removeprefix("www.") not in platne]
            if przed != len(unikalne):
                print("  [cele] odsiane platne publikacje: %d z %d"
                      % (przed - len(unikalne), przed), flush=True)

        # I TAK SAMO HOSTY, U KTORYCH KOMENTARZ DWA RAZY NIE WSZEDL.
        #
        # Ta sama wada co przy platnych, o kilkanascie linii dalej w tym samym
        # bloku. `hosty_gdzie_komentarz_nie_wchodzi` bylo pytane dopiero
        # wewnatrz `mozna_komentowac`, czyli PO `wybierz_cele` — a wiec model
        # placil za ocene celow na hostach, o ktorych juz z dziennika wiemy, ze
        # nic tam nie wchodzi. Odpowiedz jest darmowa: czyta plik z dysku, nie
        # rusza sieci, wiec nie ma powodu, zeby stala za platna ocena.
        #
        # ZMIERZONE 30 sierpnia 2026: 11 nieudanych komentarzy z 92 prob, a
        # adresy sie powtarzaly — slowboring.com, thebignewsletter.com,
        # malone.news wracaly do oceny w kazdym przebiegu.
        #
        # HOST POROWNUJEMY DOKLADNIE TAK JAK ZAPORA: samo `netloc.lower()`, bez
        # zdejmowania `www.`, bo `hosty_gdzie_komentarz_nie_wchodzi` buduje
        # klucze z adresow w dzienniku rowniez bez zdejmowania. Inna
        # normalizacja odsialaby tutaj co innego, niz odrzuci `mozna_komentowac`
        # — a wtedy przedplata i zapora rozjechalyby sie po cichu.
        #
        # WYPISUJEMY NAZWY, NIE SAMA LICZBE. To sito wycina cel PRZED ocena,
        # wiec wyjasniajacy komunikat z `mozna_komentowac` („dwa razy nic tam
        # nie weszlo") nigdy sie nie pokaze — sito jest jedynym miejscem, gdzie
        # widac, KTORY host wypadl. Bez nazw blednie zamkniety host wygladalby
        # w logu jak brak kandydatow.
        martwe = browser.hosty_gdzie_komentarz_nie_wchodzi()
        if martwe:
            from urllib.parse import urlparse as _up_m
            przed = len(unikalne)
            wyciete = sorted({_up_m(x.get("url", "")).netloc.lower()
                              for x in unikalne
                              if _up_m(x.get("url", "")).netloc.lower() in martwe})
            unikalne = [x for x in unikalne
                        if _up_m(x.get("url", "")).netloc.lower()
                        not in martwe]
            if przed != len(unikalne):
                print("  [cele] odsiane hosty bez wejscia komentarza: %d z %d"
                      " (%s)" % (przed - len(unikalne), przed,
                                 ", ".join(wyciete[:6])), flush=True)

        # I TRZECIE SITO: ADRESY, POD KTORYMI JUZ STOIMY.
        #
        # `juz_sie_odezwalismy` bylo pytane dopiero w `wystaw_komentarz`, czyli
        # PO ocenie celu, PO napisaniu komentarza i PO sprawdzeniu faktow — trzy
        # platne wywolania na tekst, ktory i tak nie wyjdzie. Zewnetrzna analiza
        # segmentu komentarzy (5 wrzesnia 2026) zmierzyla 15 takich celow.
        #
        # Odpowiedz jest darmowa: dziennik zapisuje adres kazdego udanego
        # komentarza od poczatku. Sprawdzenie w przegladarce ZOSTAJE jako druga
        # siatka — dziennik nie wie o komentarzach wystawionych recznie przez
        # wlasciciela, a drugi komentarz pod tym samym tekstem to podpis bota.
        stali = browser.adresy_gdzie_juz_komentowalismy()
        if stali:
            przed = len(unikalne)
            unikalne = [x for x in unikalne
                        if str(x.get("url", "")).split("?")[0].rstrip("/")
                        not in stali]
            if przed != len(unikalne):
                print("  [cele] odsiane adresy, pod ktorymi juz stoimy: %d z %d"
                      % (przed - len(unikalne), przed), flush=True)

        # CZWARTE SITO: ZA STARE I PONAD LIMIT AUTORA (1.10.2026) — `kanal.odsiej_cele`.
        # Wyszukiwarka oddaje teksty trafne, nie swieze: 7 z 12 komentarzy pod
        # artykulami szlo pod teksty starsze niz 2 miesiace, z zerem wyswietlen.
        unikalne = _sito_celow(kanal, unikalne, limit_autorow, notki=False)
        cele = stages.wybierz_cele(conn, run_id, unikalne)

        # SZUKAJ, AZ ZNAJDZIESZ — DECYZJA WLASCICIELA 31 SIERPNIA.
        #
        # Dotad bylo: jedna pula, jedna ocena, koniec. Jesli z trzynastu
        # kandydatow przechodzil jeden, wychodzil JEDEN komentarz i przebieg
        # szedl dalej — mimo ze plan mowil pietnascie. Zmierzone tego dnia:
        #     [cele] warte komentarza: 0/15, potem 3/17
        # czyli dwie proby na przebieg i trzy komentarze z pietnastu.
        #
        # Teraz dobieramy kolejne partie, dopoki nie mamy tylu celow, ile
        # przewiduje plan na TEN przebieg. Kazda runda losuje inne hasla
        # (`szukaj_nowych` losuje z puli), wiec kolejna partia to inne konta,
        # nie te same odsiane drugi raz.
        #
        # TRZY OGRANICZNIKI, BO „AZ ZNAJDZIE" BEZ NICH ZNACZY „W NIESKONCZONOSC":
        #   - `RUNDY_SZUKANIA_CELOW` prob (kazda to jedno platne wywolanie oceny),
        #   - czas przebiegu, ten sam co wszedzie,
        #   - runda, ktora nie przyniosla ANI JEDNEGO nowego adresu, konczy
        #     szukanie: wyszukiwarka oddaje to samo, wiec kolejna nie pomoze.
        #
        # ODSTEPY SIE NIE ZMIENIAJA. Wiecej celow to nie szybsze pisanie —
        # `rytm()` nadal trzyma 5-15 minut miedzy komentarzami. Wlasciciel byl
        # jednoznaczny: „nie chodzi o LICZBE, tylko o ODSTEPY".
        rundy = 1
        while (len(cele) < ile
               and rundy < config.RUNDY_SZUKANIA_CELOW
               and zostal_czas("komentarze")):
            rundy += 1
            print("  [cele] mam %d z %d — runda %d szukania"
                  % (len(cele), ile, rundy), flush=True)
            dobrane = [x for x in kanal.szukaj_nowych()
                       if x.get("rodzaj") != "notka" and x.get("url")
                       and x["url"] not in widziane]
            if not dobrane:
                print("  [cele] wyszukiwarka nie oddaje juz nic nowego"
                      " — koncze szukanie", flush=True)
                break
            for x in dobrane:
                widziane.add(x["url"])
            if platne:
                from urllib.parse import urlparse as _up2
                dobrane = [x for x in dobrane
                           if _up2(x["url"]).netloc.lower().removeprefix("www.")
                           not in platne]
            # Kolejne partie ida prosto do platnego `wybierz_cele`, wiec musza
            # przejsc PRZEZ TE SAME trzy sita co pula pierwsza. Bez tego runda
            # druga i dalsze kupowaly ocene dokladnie tych hostow, ktore runda
            # pierwsza odsiala za darmo.
            if martwe:
                from urllib.parse import urlparse as _up3
                dobrane = [x for x in dobrane
                           if _up3(x["url"]).netloc.lower() not in martwe]
            if stali:
                przed = len(dobrane)
                dobrane = [x for x in dobrane
                           if str(x["url"]).split("?")[0].rstrip("/") not in stali]
                if przed != len(dobrane):
                    print("  [cele] runda %d: odsiane juz skomentowane adresy: %d z %d"
                          % (rundy, przed - len(dobrane), przed), flush=True)
            dobrane = _sito_celow(kanal, dobrane, limit_autorow, notki=False)
            if not dobrane:
                continue
            cele = cele + stages.wybierz_cele(conn, run_id, dobrane)
        if rundy > 1:
            print("  [cele] po %d rundach: %d celow"
                  % (rundy, len(cele)), flush=True)
        # Rundy oceniaja partie osobno, wiec ten sam autor moze wrocic z dwoch.
        cele = limit_autorow.odsiej(cele)
        # CZY AUTOR ODPOWIADA KOMENTUJACYM (28.10.2026, `odpowiadalnosc.py`): autorzy, ktorzy nikomu nie
        # odpisuja, na koniec kolejki (nie wykluczeni; czesc bez kary).
        cele = _wedlug_odpowiadalnosci(kanal, cele, notki=False)

        # E15 — swiezy cel na wylosowanych miejscach (`uloz_wedlug_swiezosci`).
        cele = uloz_wedlug_swiezosci(cele, "%s-artykuly" % run_id)
        for cel in cele[:ile]:
            if not zostal_czas("komentarze"):
                return
            # Pytamy o prawo do komentowania PRZED pisaniem. Inaczej caly koszt
            # — strona, trzy warianty, sprawdzenie faktow — szedl na tekst,
            # ktorego i tak nie da sie wystawic, a miejsce z dziennego limitu
            # i tak przepadalo.
            if not browser.mozna_komentowac(cel["url"]):
                continue
            strony = browser.read_pages([cel["url"]])
            if not strony or not strony[0].get("text"):
                continue
            # `co_dodamy` PRZEZ GRANICE, NA KTOREJ GINELO. `wybierz_cele`
            # zapisuje przy kazdym przyjetym celu jedna konkretna rzecz, ktora
            # warto pod tym wpisem dodac, `comment_on` to czyta — a tutaj szedl
            # sam `strony[0]`, wiec model nigdy tej notatki nie widzial.
            # Zmierzone atrapa promptu 2 wrzesnia 2026: ze slownikiem z polem
            # notatka jest w 3 promptach na 3, bez pola w 0 na 3. Platne:
            # 68 wywolan `cele` = 0,6056 USD od 25 sierpnia za pole wyrzucane
            # do kosza, przy prompcie, ktory czyni je warunkiem przyjecia celu.
            # (Kanal ustawia dekorator nad `komentarze` — obejmuje takze
            # `wybierz_cele` wyzej i `zweryfikuj` w srodku `comment_on`.)
            # E21 — PAMIEC ROZMOWCY (`pamiec_do_celu`), ramie po adresie celu.
            cel["_e21"] = pamiec_do_celu(cel.get("uchwyt"), cel.get("url", ""))
            out = stages.comment_on(
                conn, run_id,
                {**strony[0], "co_dodamy": cel.get("co_dodamy", ""),
                 "pamiec": cel["_e21"]["tekst"],
                 # E23 — MANIERA KOMENTARZA (`dane_maniery`): ramie po adresie celu.
                 **dane_maniery(cel, "%s %s" % (strony[0].get("title", ""), strony[0].get("text", "")),
                                run_id=run_id, zadanie="komentarz_pod_artykulem", wyslij=wyslij)})
            dobre = [k for k in out["candidates"]
                     if k.get("comment") and k.get("safe_to_post")]
            if not dobre:
                # CEL PRZEPADAL PO CICHU. „Wszyscy zamilkli" i „wszystkich
                # zdjela zapora" wygladaly stad identycznie — czyli dwa zupelnie
                # rozne problemy nie do odroznienia. Zmierzone na dzienniku
                # systemowym za 18 dni: 8 celow na 196 wywolan przepadlo przez
                # cisze wszystkich kandydatow, okolo pol celu dziennie.
                cisze = sum(1 for k in out["candidates"] if not k.get("comment"))
                print("  CEL BEZ KOMENTARZA — %d z %d milczalo, %d zdjela zapora"
                      % (cisze, len(out["candidates"]),
                         len(out["candidates"]) - cisze), flush=True)
                zapisz_cisze(cel, "artykul", out, przydzial["e14"])
                continue
            # Oceny tekstu, ktory wychodzi (zasady stylu, podloga), do dziennika razem z ramieniem — `pola_maniery`.
            cel["_zasady_stylu"] = dobre[0].get("zasady_stylu") or []
            cel["_podloga"] = dobre[0].get("podloga") or ""
            if wyslij:
                if not rytm("komentarz", "komentarze", rytm_stanu):
                    return
                wynik = browser.wystaw_komentarz(
                    cel["url"], dobre[0]["comment"], wyslij=True,
                    kontekst={**opis_celu(cel),
                              "otwarcie": (out.get("otwarcie") or "")[:60],
                              "postawa": out.get("postawa") or "",
                              **ramiona_komentarza(cel, "artykul",
                                                   przydzial["e14"])})
                # Rytm odmierza sie NIEZALEZNIE od wyniku: przegladarka byla
                # otwarta, strona wczytana, tekst wpisany — nastepne dzialanie
                # ma czekac tyle samo, co po komentarzu udanym.
                rytm_stanu["komentarz"] = True
                # DALEJ IDZIEMY TYLKO PO POTWIERDZENIU. `wystaw_komentarz`
                # oddaje slownik, w ktorym `wyslane` to jedyny dowod: ustawia
                # je `potwierdz_komentarz`, czyli pytanie do Substacka, a nie
                # samo klikniecie. Ten wynik byl tu IGNOROWANY, wiec kazda
                # z trzech linii nizej wykonywala sie takze wtedy, gdy
                # komentarz nie wszedl — a nie wchodzil w 11 probach na 92
                # (pomiar z 30 sierpnia 2026). Ceny tego bledu byly trzy:
                #   - `zapamietaj_komentarz` palilo publikacje na
                #     ODSTEP_DNI_NA_PUBLIKACJE = 4 dni za komentarz, ktorego
                #     tam nie ma,
                #   - `zapomnij_platny_host` kasowalo host z listy platnych
                #     wbrew wlasnemu opisowi („UDANY komentarz kasuje host"),
                #     wiec ta sama platna publikacja wracala do oceny,
                #   - licznik rosl mimo braku komentarza — a to na nim stoi
                #     alarm „agent robi mniej, niz deklaruje".
                # To samo `wyslane` decyduje o polu `udane` w dzienniku
                # (`dopisz_wynik`), wiec licznik przebiegu mowi teraz to samo,
                # co pomiar z dziennika.
                #
                # POMINIECIE NIE LICZY SIE DO DNIA — decyzja, nie przeoczenie.
                # `wystaw_komentarz` oddaje przy pominieciu `{"wyslane": True,
                # "pominiete": True}`, wiec sam warunek na `wyslane` je
                # przepuszczal: licznik przebiegu rosl o 1, `zapamietaj_
                # komentarz` i `zapomnij_platny_host` odpalaly, a dziennik
                # dostawal ZERO wpisow (`wystaw_komentarz` swiadomie pominiec
                # nie zapisuje). Czyli dokladnie ta rozbieznosc podsumowania
                # z pomiarem, ktora ta poprawka miala zamknac.
                #
                # DLACZEGO NIE LICZYMY. Dzienny przydzial komentarzy liczy sie
                # z dzialan UDANYCH, wiec policzone pominiecie zjada slot za
                # cos, co sie nie wydarzylo. Gorzej: `juz_sie_odezwalismy`
                # oddaje True takze wtedy, gdy nie odczytalo naszego id („nie
                # wiem, czyli nie ryzykuje") — awaria `/public_profile`
                # wystarczy. Przy liczeniu pominiec jedna taka awaria wypalilaby
                # caly dzienny budzet komentarzy bez ani jednego komentarza.
                # Nie liczac ich, przebieg po prostu probuje dalej z nastepnym
                # celem — a to jest zachowanie, ktorego chcemy.
                #
                # `zapamietaj_komentarz` i `zapomnij_platny_host` tym bardziej
                # nie moga odpalic: pierwsze paliloby publikacje na
                # ODSTEP_DNI_NA_PUBLIKACJE = 4 dni, drugie zdejmowaloby host
                # z listy platnych — jedno i drugie na podstawie komentarza,
                # ktorego w tym przebiegu nie napisalismy.
                if wynik.get("pominiete"):
                    print("  (pominiete — nie licze do normy dnia)", flush=True)
                    continue
                if not wynik.get("wyslane"):
                    continue
                # Zapamietujemy U KOGO, zeby nie wracac tam za kilka dni.
                kanal.zapamietaj_komentarz(cel)
                limit_autorow.zapisz(cel)
                # I zdejmujemy host z listy platnych, jesli tam byl: skoro
                # komentarz wszedl, ustawienia sie zmienily.
                from urllib.parse import urlparse as _up
                browser.zapomnij_platny_host(
                    _up(cel.get("url", "")).netloc)
            zrobione["komentarze"] += 1

    # --- 3b. dyskusje pod cudzymi notkami -------------------------------------
    # Ten sam powod, co przy `komentarze` — z drugim kanalem.
    # Notki, pod ktorymi ten przebieg juz byl (z komentarzem albo bez) — druga
    # runda (`nadwyzka_pod_notkami`) nie placi drugi raz za ten sam cel.
    odwiedzone_notki: set[str] = set()

    @stages._na_kanal("komentarz@notka")
    def dyskusje(ile: int | None = None, nadwyzka: bool = False) -> None:
        """Wejscie w rozmowe pod cudza notka.

        Dla swiezego konta to najwazniejsze miejsce: pod notkami toczy sie
        rozmowa, a kanal promuje watki, ktore zyja. Komentarz pod artykulem
        czyta kilka osob; sensowna uwaga pod zywa notka trafia do calego watku.

        `ile` i `nadwyzka` (19.10.2026): druga runda po bloku artykulow, na
        miejsca, ktorych tamten nie zapelnil — `nadwyzka_pod_notkami`. Wpis
        w dzienniku dostaje wtedy `przydzial="nadwyzka"`.
        """
        # Miejsca pod notkami — `przydzial_komentarzy` (poza E14 to
        # `max(1, N // 2)`, jak dotad), a w drugiej rundzie — `ile`.
        miejsca = przydzial["notki"] if ile is None else ile
        if not miejsca:
            return
        # Dwa zrodla, bo jedno bylo glodowe: przeglad pokazal DWA cele na
        # przebieg, oba z zerem odpowiedzi. Wyszukiwarka oddaje notki spoza
        # naszego kregu, czyli dokladnie tych ludzi, o ktorych nam chodzi.
        notki = kanal.notki_z_kanalu() + [
            {"id": x.get("id"), "tekst": x.get("opis") or x.get("tytul") or "",
             "autor": x.get("pub") or "", "reakcje": x.get("reakcje") or 0,
             "odpowiedzi": x.get("komentarze") or 0, "url": x.get("url") or "",
             "data": x.get("data") or "", "skad": x.get("skad") or "",
             # Wyszukiwarka oddaje uchwyt autora jako `uchwyt` (kanal ma `handle`); bez tego pamiec rozmowcy i `komu`
             # w dzienniku byly puste dla notek z wyszukiwarki (przeglad 28.10).
             "handle": x.get("uchwyt") or ""}
            for x in kanal.szukaj_nowych() if x.get("rodzaj") == "notka"]
        notki = [n for n in notki
                 if n.get("id") and str(n["id"]) not in odwiedzone_notki]
        # SITO PRZED OCENA (1.10.2026) — `kanal.odsiej_cele`: notki starsze niz
        # `MAKS_WIEK_NOTKI_DO_KOMENTARZA_H`, ciche (0 reakcji i 0 komentarzy)
        # i ponad limit autora odpadaja; zywe watki ida najpierw.
        notki = _sito_celow(kanal, notki, limit_autorow, notki=True)
        if not notki:
            return
        cele = stages.wybierz_cele(
            conn, run_id,
            [{"tytul": n["tekst"][:120], "opis": n["tekst"], "pub": n["autor"],
              "uchwyt": n.get("handle", ""),
              "komentarze": n["odpowiedzi"], "reakcje": n["reakcje"],
              "url": n["url"], "id": n["id"], "data": n.get("data", ""),
              "skad": n.get("skad", "kanal")} for n in notki])
        # SUFIT TEGO BLOKU JEST DODATKOWY, NIE WSPOLNY — i to jest swiadome.
        # Blok pod artykulami wzial juz do `na_teraz["komentarze"]`, ten bierze
        # jeszcze polowe tego samego przydzialu, wiec jeden przebieg moze
        # wystawic do N + N//2. Odjecie `zrobione["komentarze"]` ZMNIEJSZYLOBY
        # liczbe publikacji, a doktryna mowi odwrotnie.
        #
        # Zmierzone na 51 przebiegach (18.08-02.09.2026): przydzial jest
        # realizowany w 38 procentach (srednio 1,98 wystawione przy 5,27
        # przydzielonych), sufit ruszyl DWA razy — 22.08 (4 -> 5) i 01.09
        # (4 -> 6, dokladnie N + N//2) — i ani jedna doba z szesnastu nie
        # przekroczyla przez to budzetu dobowego. Powod jest strukturalny, nie
        # szczesliwy: `zostalo` liczy sie od nowa z dziennika na poczatku
        # KAZDEGO przebiegu, wiec nadmiar jednego zabiera z puli nastepnym.
        # ZYWE NAJPIERW (1.10.2026). Ocena celow wybiera po temacie, a kolejnosc
        # przyjetych decyduje, ktore miejsca zostana wypelnione — cichy watek
        # idzie tylko jako uzupelnienie. Zmierzone: NIA pisze pod notkami z
        # mediana 8 reakcji i 2 komentarzy (48% z reakcja), NIE pisala pod 3 i 0 (8%).
        cele = _zywe_najpierw(kanal, limit_autorow.odsiej(cele))
        # CZY AUTOR ODPOWIADA KOMENTUJACYM (28.10.2026) — jak w bloku pod artykulami.
        cele = _wedlug_odpowiadalnosci(kanal, cele, notki=True)
        # E15 — swiezy cel na wylosowanych miejscach (`uloz_wedlug_swiezosci`).
        cele = uloz_wedlug_swiezosci(cele, "%s-notki" % run_id)
        for cel in cele[:miejsca]:
            if not zostal_czas("dyskusje"):
                return
            odwiedzone_notki.add(str(cel.get("id")))
            # Drugie miejsce, w ktorym ginelo `co_dodamy` — patrz komentarz przy
            # bloku komentarzy pod artykulami. Tu slownik jest sklecony od zera,
            # wiec pole trzeba dopisac jawnie.
            # (Kanal ustawia dekorator nad `dyskusje` — patrz blok wyzej.)
            # E21 — PAMIEC ROZMOWCY (`pamiec_do_celu`), ramie po adresie notki.
            cel["_e21"] = pamiec_do_celu(cel.get("uchwyt"),
                                         cel.get("url") or cel.get("id") or "")
            out = stages.comment_on(
                conn, run_id,
                {"title": cel.get("tytul", ""), "text": cel.get("opis", ""),
                 "author": cel.get("pub", ""), "url": cel.get("url", ""),
                 "co_dodamy": cel.get("co_dodamy", ""),
                 "pamiec": cel["_e21"]["tekst"],
                 # E23 — MANIERA KOMENTARZA (`dane_maniery`): ramie po adresie notki.
                 **dane_maniery(cel, cel.get("opis", ""), run_id=run_id, zadanie="komentarz_pod_notka",
                                wyslij=wyslij)})
            dobre = [k for k in out["candidates"]
                     if k.get("comment") and k.get("safe_to_post")]
            if not dobre:
                # To samo, co w bloku komentarzy pod artykulami — patrz tam.
                cisze = sum(1 for k in out["candidates"] if not k.get("comment"))
                print("  CEL BEZ KOMENTARZA — %d z %d milczalo, %d zdjela zapora"
                      % (cisze, len(out["candidates"]),
                         len(out["candidates"]) - cisze), flush=True)
                zapisz_cisze(cel, "notka", out, przydzial["e14"])
                continue
            cel["_zasady_stylu"] = dobre[0].get("zasady_stylu") or []
            cel["_podloga"] = dobre[0].get("podloga") or ""
            if wyslij:
                if not rytm("komentarz", "dyskusje", rytm_stanu):
                    return
                # `rodzaj="komentarz"`, bo to jest komentarz — pod cudza
                # notka zamiast pod cudzym artykulem. Liczy sie do tej samej
                # normy, z ktorej bierzemy na to miejsce kilka linii wyzej.
                # OTWARCIE I POSTAWA JADA TAKZE STAD, tak jak w bloku wyzej.
                # Dotad szedl sam `opis_celu`, wiec przydzielona postawa i
                # przydzielone otwarcie nie trafialy do dziennika — a wg
                # pomiaru z `browser.py` (siedem dni: 29 wpisow `odpowiedz`,
                # z czego 23 to komentarze pod cudzymi notkami) to WLASNIE
                # ten blok daje wiekszosc wypowiedzi. Rozklad postaw i
                # roznorodnosc otwarc byly wiec mierzone na jednej szostej
                # materialu.
                wynik = browser.wystaw_odpowiedz(
                    cel["id"], dobre[0]["comment"], wyslij=True,
                    kontekst={**opis_celu(cel),
                              "otwarcie": (out.get("otwarcie") or "")[:60],
                              "postawa": out.get("postawa") or "",
                              **ramiona_komentarza(cel, "notka",
                                                   przydzial["e14"]),
                              **({"przydzial": "nadwyzka"} if nadwyzka else {})},
                    rodzaj="komentarz")
                rytm_stanu["komentarz"] = True
                # Jak przy komentarzu pod artykulem: `wyslane` ustawia
                # `potwierdz_odpowiedz`, czyli sprawdzenie w watku, a nie samo
                # klikniecie. Wynik byl tu ignorowany, wiec licznik rosl takze
                # po 7 nieudanych odpowiedziach z 47 (pomiar z 30 sierpnia).
                # I tak samo pominiecie: `wystaw_odpowiedz` oddaje wtedy
                # `wyslane=True` bez zadnego wpisu w dzienniku — patrz dluzsze
                # uzasadnienie w bloku `komentarze()`.
                if wynik.get("pominiete") or not wynik.get("wyslane"):
                    continue
            limit_autorow.zapisz(cel)
            zrobione["komentarze"] += 1

    # --- 3c-0. nowi ludzie do ruchu wychodzacego, bez wczesniejszego kontaktu ---
    # Liczone RAZ na przebieg i wspolne dla obserwacji i subskrypcji: wyszukiwarka i
    # kanal notek to dwie sesje przegladarki. Patrz `config.NOWI_BEZ_KONTAKTU`.
    pula_nowych: list[str] | None = None

    def nowi_z_kanalu() -> list[str]:
        nonlocal pula_nowych
        if pula_nowych is None:
            try:
                nowi = getattr(kanal, "nowi_kandydaci", None)
                pula_nowych = (nowi(czysty=lambda t: stages.bez_wstrzykniecia(t)[0])
                               if callable(nowi) else [])
            except Exception as exc:            # noqa: BLE001
                # Zrodlo uzupelniajace. Jego awaria nie moze zabrac obserwacji
                # ani subskrypcji z historii komentarzy.
                print("  [nowi] nie udalo sie zebrac kandydatow (%s) — zostaje sama"
                      " historia komentarzy" % type(exc).__name__, flush=True)
                pula_nowych = []
            else:
                print("  [nowi] %d swiezych, trafnych tematycznie autorow z kanalu i"
                      " wyszukiwarki" % len(pula_nowych), flush=True)
        return pula_nowych

    # --- 3c. obserwowanie nowych: to, co poszerza krąg ------------------------
    def obserwuj() -> None:
        """Obserwuje autorów, których teksty faktycznie czytaliśmy.

        Bez tego agent kręciłby się w kółko po tych samych jedenastu
        publikacjach: kanał czytelnika pokazuje to, co obserwujemy, a my nie
        obserwowaliśmy nikogo. Każda nowa obserwacja poszerza pulę ludzi, do
        których w ogóle możemy się odezwać.

        Obserwujemy TYLKO tych, u których naprawdę byliśmy — nie z listy
        podpowiedzi. Obserwowanie kogoś, kogo się nie czytało, to zbieranie
        nazwisk, a nie budowanie kręgu.

        ODWIESZONE 2026-09-01. Stalo tu „WYCOFANE 2026-08-23. Substack zdjal
        przycisk «Follow» z profili" — i to zdanie nie bylo prawda.

        POMIAR Z 23 SIERPNIA BYL DOBRY, WNIOSEK ZLY. Szesc profili naprawde
        nie mialo slowa „Follow" w HTML, bo przycisk siedzi w menu pod kolkiem
        „..." obok „Subscribe" i „Message", a Substack rysuje to menu DOPIERO
        PO KLIKNIECIU. W HTML zamknietej strony go nie ma i byc nie moze —
        czytanie HTML-a nie moglo rozstrzygnac tego pytania.

        Wniosek pociagnal za soba trzy rzeczy naraz i to one kosztowaly
        dziewiec dni: budzet `follow` zszedl do zera, ten blok przestal cokolwiek
        robic, a `norma.NIEWYKONALNE` wytlumaczylo powstale zero zdaniem
        o zdjetym przycisku. Zero, ktore ma wyjasnienie, przestaje wygladac na
        problem — dlatego nikt nie zapytal ponownie.

        Zmierzone ponownie 1 wrzesnia 2026 na zywej sesji, przez OTWARCIE menu
        (bez klikania czegokolwiek w srodku): na trzech profilach nieobserwowanych
        menu ma pozycje „Follow", na trzech obserwowanych — „Unfollow". Droga
        do przycisku i zmierzone etykiety stoja przy `browser.obserwuj_profil`.

        NIE ZMIENIA SIE ZASADA, KTOREJ TA FUNKCJA BRONI OD PIERWSZEGO DNIA:
        nadal nie tykamy widgetow „kogo obserwowac", bo to lista podpowiedzi.
        Bierzemy wylacznie hosty z naszej historii czytania.

        WYBOR CELU PRZESTAL BYC LOSEM (1 wrzesnia 2026). Historia czytania
        nadal jest jedynym zrodlem, ale nie idzie juz do losowania w calosci:
        `cele_wedlug_pierwszenstwa` odcina hosty, u ktorych ostatni raz
        komentowalismy przed przestawieniem konta na AI (53 z 94 zmierzone
        tego dnia — blogi o jedzeniu, zdrowiu, modzie i literaturze),
        i stawia na poczatku te, ktore juz zareagowaly na nasza tresc.

        DLACZEGO AKURAT TU TO BOLI NAJBARDZIEJ. Obserwacja WYSYLA
        POWIADOMIENIE MAILEM, a nasza lista obserwowanych jest publiczna
        i Substack nie daje jej ukryc (subskrypcje maja ustawienie
        prywatnosci, obserwacje nie). Losowy host sprzed przestawienia konta
        to nie jest neutralne pudlo — to zaproszenie na profil o AI wyslane
        komus, kto czytal u nas o czym innym, plus publiczny slad.

        PULA JEST ODSIEWANA PRZED LOSOWANIEM (poprawka z 1 wrzesnia 2026).
        Historia komentarzy zawiera takze ludzi, ktorych juz obserwujemy —
        zmierzone: 26 obserwowanych wobec 92 hostow w historii. Losowanie bez
        odsiewu zjadalo na takim trafieniu caly dzienny slot i zapisywalo go
        jako porazke. Szczegoly przy `browser.OBSERWOWANI`.

        Jeszcze wczesniejsza diagnoza tez byla bledna: myslalem, ze bierzemy
        uchwyt PUBLIKACJI zamiast uchwytu CZLOWIEKA. Sprawdzone na zywym API —
        dla wszystkich pieciu hostow z historii oba uchwyty sa identyczne.
        Nie o to chodzilo ani wtedy, ani teraz.

        PULA PRZESTALA BYC SAMA HISTORIA CZYTANIA (1 wrzesnia 2026, wieczor).
        Odkad reakcja na nasza tresc niesie uchwyt, reagujacy jest celem
        WPROST — 62 z 69 takich osob nie ma w historii komentarzy zadnego
        hosta i byly dla tego bloku niewidzialne. Zdanie „bierzemy wylacznie
        hosty z naszej historii czytania" dotyczy nadal LISTY PODPOWIEDZI
        Substacka i tego sie trzymamy; czlowiek, ktory sam do nas napisal albo
        dwa razy polubil nasza notke, nie jest podpowiedzia algorytmu.
        Hamulce, ktore maja z tego nie zrobic automatu odwzajemniajacego, stoja
        przy `ODSTEP_OD_REAKCJI_H`.
        """
        if not na_teraz.get("follow"):
            return
        historia = kanal._historia()
        if not historia and not config.NOWI_BEZ_KONTAKTU:
            return

        # ODSIEW PRZED LOSOWANIEM, A NIE PO NIM — i to jest cala roznica.
        #
        # Do 1 wrzesnia 2026 pula szla do losowania w calosci, a budzet ciety
        # byl przez `kandydaci[:1]`. Trafienie na kogos, kogo juz obserwujemy,
        # konczylo wiec dzien: `obserwuj_profil` slusznie nie klikalo nic,
        # dziennik zapisywal PORAZKE, a slot dnia przepadal. Zmierzone tego
        # dnia na zywym koncie: 26 obserwowanych, 92 hosty w historii, 8 na
        # pewno wspolnych juz po samym mapowaniu nazwy hosta (naprawde wiecej,
        # bo `www.malone.news` to `rwmalonemd`) — czyli okolo jednego dnia na
        # siedem zjadanego na pustym losowaniu i zapisywanego jako awaria.
        #
        # Pamiec czytamy RAZ na blok: to jeden plik z dysku, a nie zapytanie
        # do Substacka. Zrzut listy robi pomiar, ktory i tak chodzi — patrz
        # `browser.OBSERWOWANI`.
        pamiec = browser.kogo_obserwujemy()
        # KRYTERIUM PRZED LOSEM. Do 1 wrzesnia 2026 pula szla przez `shuffle`
        # bez ZADNEGO kryterium — ani wielkosci, ani tematu, ani jezyka, ani
        # swiezosci. `cele_wedlug_pierwszenstwa` wycina hosty, ktorych ostatni
        # komentarz jest sprzed przestawienia konta na AI (53 z 94 zmierzone
        # tego dnia), i stawia na poczatku te, ktore juz zareagowaly na nasza
        # tresc. Los zostaje, ale juz tylko wewnatrz poziomu.
        wszyscy, rachunek = cele_wedlug_pierwszenstwa(historia)
        # NOWI LUDZIE BEZ WCZESNIEJSZEGO KONTAKTU (4.10.2026) — na POCZATEK kolejki.
        # Patrz `config.NOWI_BEZ_KONTAKTU` i `nowi_z_kanalu`.
        if config.NOWI_BEZ_KONTAKTU:
            wszyscy = list(dict.fromkeys(nowi_z_kanalu() + wszyscy))
        kandydaci = [h for h in wszyscy
                     if not browser.czy_juz_obserwujemy(h, pamiec)]
        print("  pula: %d hostow w historii, %d odsianych tematycznie"
              " (ostatni komentarz sprzed %s), %d z reakcja na nasza tresc;"
              " reagujacych z uchwytem %d, w puli %d (%d juz nas czyta,"
              " %d ponizej progu, %d mlodszych niz %d h);"
              " %d zostaje po odsianiu obserwowanych"
              % (rachunek["wszystkich"], rachunek["sprzed_przestawienia"],
                 PRZESTAWIENIE_KONTA_NA_AI, rachunek["ze_skutkiem"],
                 rachunek["reagujacy_z_uchwytem"], rachunek["reagujacy"],
                 rachunek["reagujacy_juz_czyta"], rachunek["reagujacy_slabi"],
                 rachunek["reagujacy_swiezy"], rachunek["odstep_h"],
                 len(kandydaci)), flush=True)
        if not kandydaci:
            # PULA WYCZERPANA TO STAN POPRAWNY, NIE AWARIA — ale musi zostawic
            # slad, bo inaczej wraca stary problem w nowym przebraniu: blok bez
            # wpisu wyglada na blok, ktory sie nie odbywa. `obserwacja_pominieta`
            # jest poza `norma.RODZAJE`, wiec nie liczy sie ani do wykonanych,
            # ani do nieudanych — patrz `browser.obserwuj_profil`.
            #
            # NIE WRACAMY DO LOSU Z CALOSCI, i to jest decyzja, nie
            # przeoczenie. Odsiew tematyczny nie jest preferencja, tylko
            # granica: host sprzed przestawienia konta dostaje od nas maila
            # z zaproszeniem na profil o AI, ktorego nie chcial. Zero
            # z podanym powodem jest uczciwe; zero udajace wynik nie.
            if wyslij:
                browser.zapisz_w_dzienniku(
                    "obserwacja_pominieta", udane=True,
                    powod=(powod_pustej_puli(rachunek)
                           if not wszyscy else
                           # „HOSTOW" JUZ BY KLAMALO. Od 1 wrzesnia 2026 w puli
                           # stoja takze reagujacy, ktorych w historii
                           # komentarzy nie ma wcale — powod ma podac oba
                           # poziomy osobno, inaczej wraca zero bez powodu.
                           "pula wyczerpana: wszystkie %d celow juz"
                           " obserwujemy (%d hostow po odsianiu tematycznym,"
                           " %d reagujacych na nasza tresc)"
                           % (len(wszyscy), rachunek["po_przestawieniu"]
                              - rachunek["zdublowani"],
                              rachunek["reagujacy"])))
            print("  nie ma kogo obserwowac — %s"
                  % ("cala pula tematyczna juz obserwowana" if wszyscy
                     else powod_pustej_puli(rachunek)), flush=True)
            return

        # ZAPAS NA ODPADY. Petla nie chodzi juz po `kandydaci[:budzet]`, bo
        # host, ktorego uchwytu nie ustalilismy, i host, ktory okazal sie juz
        # obserwowany, NIE SA PROBA i nie moga zjadac slotu. Zapas domyka to
        # od gory: bez niego przebieg z pamiecia rozjechana wobec Substacka
        # potrafilby obejsc wszystkie 92 hosty, a kazdy to osobna sesja
        # przegladarki. Cztery, bo zmierzony odsetek juz-obserwowanych w puli
        # to okolo 13 procent, wiec cztery pudla z rzedu to juz nie pech,
        # tylko znak, ze pamiec jest do odswiezenia.
        #
        # Od 4.10.2026 zapas jest wiekszy (12): nowe zrodlo kandydatow
        # (`nowi_z_kanalu`) daje wiecej hostow, ktorych uchwyt trzeba dopiero
        # ustalic, a taki obrot tez nie jest proba.
        ZAPAS_NA_ODPADY = 12 if config.NOWI_BEZ_KONTAKTU else 4
        proby = 0
        # DWA RODZAJE POMINIEC, BO ZOSTAWIAJA ROZNY SLAD. Pominiecie z menu
        # zapisuje `obserwuj_profil` (byl na profilu, przeczytal „Unfollow");
        # pominiecie z pamieci nie zapisuje nic, bo nic sie nie wydarzylo —
        # i dlatego tylko ono moze zostawic dzien bez ani jednego wpisu.
        z_pamieci = 0
        zostal_slad = False
        # SITO ROZMIARU TAKZE PRZY OBSERWACJI (6.10.2026, decyzja wlasciciela) —
        # patrz `config.OBSERWACJE_MAX_ODBIORCOW`. Duze konto odpada przed przerwa
        # rytmu i bez zuzycia proby, a okno ogladania rosnie jak przy subskrypcji:
        # kandydaci z wyszukiwarki ida pierwsi i sa glownie duzi, wiec staly zapas
        # konczyl sie, zanim blok doszedl do malych autorow z kanalu notek. Bez sita
        # (`None`) petla jest dokladnie taka jak do 6.10: `follow` + zapas kandydatow.
        sufit_obs = getattr(config, "OBSERWACJE_MAX_ODBIORCOW", None)
        za_duzi = 0
        obejrzani = 0
        # TO SAMO KONTO POD DWOMA ADRESAMI (19.10.2026). Pula laczy hosty
        # publikacji, `@uchwyty` z kanalu notek i wyszukiwarki, wiec jeden autor
        # wchodzil dwa razy (6.10: dwa zapytania o rozmiar i podwojny wpis
        # w podsumowaniu „15 z 17"). Dubel nie zjada miejsca w oknie ogladania.
        widziane_uchwyty: set[str] = set()
        limit_ogladania = na_teraz["follow"] + ZAPAS_NA_ODPADY
        if sufit_obs is not None:
            limit_ogladania = max(limit_ogladania,
                                  int(getattr(config, "OBSERWACJE_MAKS_OGLADANYCH", 40)))
        for host in kandydaci:
            if proby >= na_teraz["follow"]:
                break
            if obejrzani >= limit_ogladania:
                if sufit_obs is not None:
                    print("  (obejrzalem %d kandydatow do obserwacji i koncze na dzis"
                          " — reszta puli poczeka)" % obejrzani, flush=True)
                break
            obejrzani += 1
            if not zostal_czas("obserwowanie"):
                break
            # Nie `host.split(".")[0]`: przy wlasnej domenie dawalo to "www"
            # i agent probowal obserwowac konto o tej nazwie.
            uchwyt = browser.uchwyt_publikacji(host)
            if uchwyt and uchwyt.lower() in widziane_uchwyty:
                obejrzani -= 1
                continue
            if uchwyt:
                widziane_uchwyty.add(uchwyt.lower())
            # UCHWYT SPRAWDZAMY DRUGI RAZ, JUZ PO ROZWIAZANIU. Dla wlasnej
            # domeny (24 z 92 hostow w puli) nazwa konta wychodzi dopiero
            # z API, wiec odsiew po hoscie nie mial jej jak rozpoznac:
            # `www.malone.news` to `rwmalonemd`, ktorego obserwujemy od dawna.
            # Zlapane tutaj oszczedza cale wejscie na profil, a zapisana mapa
            # host->uchwyt sprawia, ze jutro odsieje sie juz przed losowaniem.
            if uchwyt and uchwyt in pamiec["uchwyty"]:
                browser.zapamietaj_obserwowanego(uchwyt, host=host)
                z_pamieci += 1
                print(f"  ({host} -> @{uchwyt} juz obserwowany wedlug pamieci"
                      f" — nie wchodze na profil)", flush=True)
                continue
            if not uchwyt:
                # POMINIECIE TEZ JEST WYNIKIEM. Cichy `continue` to dokladnie
                # ten mechanizm, przez ktory obserwacje tygodniami udawaly, ze
                # ich nie ma: blok bez sladu w dzienniku wyglada na blok, ktory
                # sie nie odbywa. Proba byla, wiec ma zostawic powod.
                if wyslij:
                    # POMINIECIE, NIE PORAZKA (4.10.2026) — jak przy subskrypcji.
                    browser.zapisz_w_dzienniku(
                        "obserwacja_pominieta", udane=True, komu=host,
                        powod=f"nie ustalilem konta autora dla {host}")
                    zostal_slad = True
                print(f"  (nie ustalilem konta dla {host} — pomijam)", flush=True)
                continue
            # SITO ROZMIARU PRZED PRZERWA RYTMU (6.10.2026) — jak przy subskrypcji.
            if wyslij and sufit_obs is not None and browser.konto_za_duze(
                    uchwyt, sufit_obs, co="obserwacje"):
                browser.zapisz_w_dzienniku(
                    "obserwacja_pominieta", udane=True, komu=uchwyt,
                    powod=browser.POWOD_ZA_DUZY)
                zostal_slad = True
                za_duzi += 1
                print(f"  (@{uchwyt} przekracza sufit {sufit_obs} odbiorcow — nie"
                      f" obserwuje, bez przerwy i bez zuzycia proby)", flush=True)
                continue
            if wyslij:
                if not rytm("komentarz", "obserwowanie", rytm_stanu):
                    break
                # OBSERWUJEMY, nie subskrybujemy. To dwie rozne rzeczy i maja
                # osobne widelki: obserwacja nie przysyla nic mailem.
                wynik_obs = browser.obserwuj_profil(uchwyt, wyslij=True)
                rytm_stanu["komentarz"] = True
                # POLE `juz_obserwowany` BYLO PRODUKOWANE I WYRZUCANE: szlo do
                # dziennika i nie czytal go w calym repo nikt. Teraz decyduje
                # o dwoch rzeczach naraz — czy slot dnia zostal zuzyty i czy
                # ten host ma jeszcze kiedykolwiek wrocic do losowania.
                if wynik_obs.get("juz_obserwowany"):
                    browser.zapamietaj_obserwowanego(uchwyt, host=host)
                    zostal_slad = True     # wpis zrobil `obserwuj_profil`
                    print(f"  ({host} -> @{uchwyt} juz obserwowany — nie liczy"
                          f" sie jako proba, biore nastepnego)", flush=True)
                    continue
                if wynik_obs.get("zrobione"):
                    # HOST, NIE SAM UCHWYT. `obserwuj_profil` zapamietal juz
                    # uchwyt, ale tylko tutaj wiadomo, z ktorego adresu on sie
                    # wzial — a pula jest lista adresow.
                    browser.zapamietaj_obserwowanego(uchwyt, host=host)
                proby += 1
                zostal_slad = True
            else:
                print(f"  (obserwowałbym: {uchwyt})", flush=True)
                proby += 1

        # DZIEN, W KTORYM NIE PROBOWALISMY ANI RAZU, MA POWIEDZIEC DLACZEGO.
        # Bez tego wpisu odsiew zalatalby jedna dziure i otworzyl te sama co
        # przedtem: blok chodzi, nie wystawia nic i nie zostawia sladu, wiec
        # z zewnatrz wyglada jak blok, ktorego nie ma.
        #
        # TYLKO WTEDY, GDY NIC INNEGO NIE ZAPISALO. Jedno zdarzenie ma zostawic
        # jeden slad: gdy `obserwuj_profil` juz zapisalo pominiecie, drugi wpis
        # o tym samym dniu tylko rozmydla dziennik. Wyjscia po czasie i po
        # hamulcu rytmu drukuja swoje wlasne powody i nie sa tym przypadkiem.
        if wyslij and proby == 0 and z_pamieci and not zostal_slad:
            browser.zapisz_w_dzienniku(
                "obserwacja_pominieta", udane=True,
                powod="pominietych %d z %d wylosowanych: znamy ich z pamieci"
                      " obserwowanych" % (z_pamieci, len(kandydaci)))
        if za_duzi:
            print("  [obserwacje] %d z %d obejrzanych przekraczalo sufit %s"
                  " odbiorcow%s"
                  % (za_duzi, obejrzani, sufit_obs,
                     " — pula nie zawiera kont w naszym rozmiarze" if not proby
                     else ""), flush=True)

    # --- 3d. subskrypcje: NAJMOCNIEJSZY sygnal, jaki umiemy wyslac ------------
    def subskrybuj() -> None:
        """Subskrybuje publikacje, ktore naprawde czytamy — i pilnuje dubli.

        Budzet `subskrypcje` byl liczony i nigdy nieuzywany — blokiem sterowal
        budzet `follow`, a funkcja i tak klikala „Subscribe". Agent subskrybowal
        wiec w tempie obserwacji: do 44 miesiecznie zamiast 6-12, i kazda z nich
        przysylala poczte do skrzynki wlasciciela.

        NAGLOWEK BLOKU MOWIL „rzadko, bo laduja w skrzynce wlasciciela" i to
        bylo cale uzasadnienie waskosci. Zmierzone 1 wrzesnia 2026: subskrypcje
        maja 11,5 procent konwersji zwrotnej wobec 3,4 procent przy obserwacji,
        czyli blok scisniety naszym kosztem byl tym, ktory dziala najlepiej.
        Widelki poszly w gore — powod i caly rachunek stoja przy
        `config.SUBSKRYPCJE_MIESIECZNIE`.

        ODSIEW DUBLI, ktorego ten blok nie mial wcale. Zmierzone na dzienniku:
        18 prob, 6 w kosz, w tym `theweeklyscrapbook` — konto zasubskrybowane
        16 sierpnia, na ktore agent wszedl ponownie 25 sierpnia i zapisal
        porazke „nie ma przycisku subskrypcja", bo przycisk mowil juz
        „Subscribed". Duble ida teraz jak pominiecia obserwacji: osobnym
        rodzajem `subskrypcja_pominieta`, ktory jest poza `norma.RODZAJE`,
        wiec nie liczy sie ani do wykonanych, ani do nieudanych — i nie zjada
        slotu.

        CZEGO ODSIEW CELOWO NIE ROBI: nie odrzuca konta dlatego, ze je
        OBSERWUJEMY. Substack pokazuje jedna wspolna liste dla obserwacji
        i subskrypcji, wiec kusi, zeby uzyc tu `browser.czy_juz_obserwujemy` —
        ale ta lista nie mowi, KTORA z dwoch rzeczy postawila tam dany uchwyt.
        Obserwowanie kogos nie subskrybuje go: przycisk „Subscribe" nadal jest
        i nadal dziala. Odsiew po tej liscie zamykalby wiec droge z 3,4 procent
        do 11,5 procent dokladnie tym ludziom, ktorych juz czytamy — zmierzone
        8 hostow z 92 na dzien pomiaru, czyli okolo 9 procent puli skazane na
        slabszy kanal na zawsze. Jedyny przypadek, ktorego przez to nie lapiemy
        z gory, to subskrypcja zrobiona RECZNIE przez wlasciciela; kosztuje ona
        JEDNO wejscie na profil, po ktorym „nie ma przycisku subskrypcja" trafia
        do dziennika i `kogo_juz_subskrybujemy` pamieta to juz na zawsze.

        REAGUJACY WCHODZI DO PULI TAKZE TUTAJ, mimo ze to blok drozszy
        spolecznie. Powod jest zmierzony: subskrypcje maja 11,5 procent
        konwersji zwrotnej wobec 3,4 procent przy obserwacji, wiec mocniejszy
        sygnal ma isc mocniejszym kanalem. Znany koszt: reagujacy bez wlasnej
        publikacji nie ma przycisku „Subscribe" — to jedno wejscie na profil,
        po ktorym `kogo_juz_subskrybujemy` zamyka go na zawsze, dokladnie tak
        samo jak `newyorker`. Obserwowanie dziala u niego dalej.
        """
        if not na_teraz.get("subskrypcje"):
            return
        historia = kanal._historia()
        if not historia and not config.NOWI_BEZ_KONTAKTU:
            return

        # TE SAME DWA POZIOMY, CO PRZY OBSERWACJI, i to jest zamierzone: jesli
        # host jest za stary tematycznie na obserwacje, to na subskrypcje —
        # ktora zaglada wlascicielowi do skrzynki i zostawia u nich slad
        # w liscie subskrybentow — jest za stary tym bardziej.
        wszyscy, rachunek = cele_wedlug_pierwszenstwa(historia)
        # NOWI LUDZIE BEZ WCZESNIEJSZEGO KONTAKTU (4.10.2026) — na POCZATEK kolejki.
        # Patrz `config.NOWI_BEZ_KONTAKTU` i `nowi_z_kanalu`.
        if config.NOWI_BEZ_KONTAKTU:
            wszyscy = list(dict.fromkeys(nowi_z_kanalu() + wszyscy))
        pamiec = browser.kogo_obserwujemy()
        zamkniete = kogo_juz_subskrybujemy()
        kandydaci = [h for h in wszyscy
                     if not czy_juz_subskrybujemy(h, zamkniete, pamiec)]
        # KONTA JUZ ZMIERZONE JAKO ZA DUZE IDA NA KONIEC KOLEJKI (4.10.2026), nie do
        # kosza: patrz `znane_za_duze`.
        duzi = znane_za_duze() if config.SUBSKRYPCJE_MAX_ODBIORCOW is not None else set()
        if duzi:
            swiezi = [h for h in kandydaci if _slug_hosta(h.lstrip("@")) not in duzi
                      and h.lstrip("@").lower() not in duzi]
            znani = [h for h in kandydaci if h not in swiezi]
            if znani:
                print("  [subskrypcje] %d kandydatow juz zmierzonych jako za duzi —"
                      " ida na koniec kolejki" % len(znani), flush=True)
            kandydaci = swiezi + znani
        print("  pula: %d hostow w historii, %d odsianych tematycznie"
              " (ostatni komentarz sprzed %s), %d z reakcja na nasza tresc;"
              " reagujacych z uchwytem %d, w puli %d (%d juz nas czyta,"
              " %d ponizej progu, %d mlodszych niz %d h);"
              " %d zostaje po odsianiu juz zasubskrybowanych"
              % (rachunek["wszystkich"], rachunek["sprzed_przestawienia"],
                 PRZESTAWIENIE_KONTA_NA_AI, rachunek["ze_skutkiem"],
                 rachunek["reagujacy_z_uchwytem"], rachunek["reagujacy"],
                 rachunek["reagujacy_juz_czyta"], rachunek["reagujacy_slabi"],
                 rachunek["reagujacy_swiezy"], rachunek["odstep_h"],
                 len(kandydaci)), flush=True)
        if not kandydaci:
            # ZERO Z POWODEM, NIE POWROT DO LOSU Z CALOSCI. Ta sama zasada, co
            # przy obserwacji: odsiew tematyczny to granica, nie preferencja.
            if wyslij:
                browser.zapisz_w_dzienniku(
                    "subskrypcja_pominieta", udane=True,
                    powod=(powod_pustej_puli(rachunek) if not wszyscy else
                           # Oba poziomy osobno — patrz ten sam komentarz
                           # w bloku obserwacji.
                           "pula wyczerpana: wszystkie %d celow juz"
                           " subskrybujemy (%d hostow po odsianiu"
                           " tematycznym, %d reagujacych na nasza tresc)"
                           % (len(wszyscy), rachunek["po_przestawieniu"]
                              - rachunek["zdublowani"],
                              rachunek["reagujacy"])))
            print("  nie ma kogo subskrybowac — %s"
                  % ("cala pula tematyczna juz zasubskrybowana" if wszyscy
                     else powod_pustej_puli(rachunek)), flush=True)
            return

        # ZAPAS NA ODPADY — ta sama liczba i ten sam powod, co przy obserwacji.
        # Host, ktorego uchwytu nie da sie ustalic z hosta, wymaga zapytania do
        # API i dopiero PO nim wiadomo, czy to dubel. Taki obrot nie jest proba
        # i nie moze zjadac slotu; zapas domyka to od gory, zeby jeden przebieg
        # nie obszedl calej puli.
        ZAPAS_NA_ODPADY = 4
        proby = 0
        z_pamieci = 0
        za_duzi = 0
        bez_publikacji = 0
        obejrzani = 0
        zostal_slad = False
        # TO SAMO KONTO POD DWOMA ADRESAMI (19.10.2026) — patrz `obserwuj`.
        widziane_uchwyty: set[str] = set()
        # LIMIT OGLADANIA ZAMIAST STALEGO ZAPASU (4.10.2026). Przy sicie rozmiaru
        # wiekszosc kandydatow odpada i zapas czterech wyczerpywal sie, zanim blok
        # znalazl choc jedno male konto. Sito jest tanie (publiczny JSON), wiec
        # wolno obejrzec do `SUBSKRYPCJE_MAKS_OGLADANYCH`; proba liczy sie
        # dopiero, gdy naprawde weszlismy na profil.
        limit_ogladania = max(
            na_teraz["subskrypcje"] + ZAPAS_NA_ODPADY,
            int(getattr(config, "SUBSKRYPCJE_MAKS_OGLADANYCH", 40)))
        przerwa_odczekana = False
        for host in kandydaci:
            if proby >= na_teraz["subskrypcje"]:
                break
            if obejrzani >= limit_ogladania:
                print("  (obejrzalem %d kandydatow i koncze na dzis — reszta puli"
                      " poczeka)" % obejrzani, flush=True)
                break
            obejrzani += 1
            if not zostal_czas("subskrypcje"):
                break
            uchwyt = browser.uchwyt_publikacji(host)
            if uchwyt and uchwyt.lower() in widziane_uchwyty:
                obejrzani -= 1          # dubel nie zjada miejsca w oknie ogladania
                continue
            if uchwyt:
                widziane_uchwyty.add(uchwyt.lower())
            # DRUGIE SPRAWDZENIE, JUZ PO ROZWIAZANIU UCHWYTU. Tanie sito wyzej
            # jest dokladne tylko dla adresow w domenie Substacka; dla wlasnej
            # domeny (24 z 92 hostow) uchwyt wychodzi dopiero z API i dopiero
            # tutaj widac, ze `www.ryanpuzycki.com` to `puzycki`, ktorego
            # zasubskrybowalismy 30 sierpnia.
            if uchwyt and uchwyt in zamkniete:
                z_pamieci += 1
                print(f"  ({host} -> @{uchwyt} juz zasubskrybowany wedlug"
                      f" dziennika — nie wchodze na profil)", flush=True)
                continue
            if not uchwyt:
                # POMINIECIE TEZ JEST WYNIKIEM — dokladnie jak przy obserwacji.
                # Cichy `continue` stal tu do 1 wrzesnia 2026 i to przez niego
                # trzy proby zapisane w dzienniku jako `komu='www'` nie mialy
                # w sobie ani slowa o tym, ktorego adresu dotyczyly.
                if wyslij:
                    # POMINIECIE, NIE PORAZKA (4.10.2026): nowe zrodlo kandydatow
                    # daje wiecej hostow, ktorych uchwytu nie da sie ustalic, a
                    # `dopisz_wynik("subskrypcja", {})` liczyl je jako nieudane akcje.
                    browser.zapisz_w_dzienniku(
                        "subskrypcja_pominieta", udane=True, komu=host,
                        powod=f"nie ustalilem konta autora dla {host}")
                    zostal_slad = True
                print(f"  (nie ustalilem konta dla {host} — pomijam)", flush=True)
                continue
            # SITO ROZMIARU PRZED PRZERWA RYTMU (4.10.2026): za duze konto odpada
            # bez czekania 5-15 minut i bez zuzycia proby. Od 19.10.2026 tak samo
            # konto bez publikacji (`browser.POWOD_BEZ_PUBLIKACJI`) — z tego
            # samego profilu, bez dodatkowego zapytania.
            powod = browser.powod_pominiecia(uchwyt) if wyslij else ""
            if powod:
                browser.zapisz_w_dzienniku(
                    "subskrypcja_pominieta", udane=True, komu=uchwyt, powod=powod)
                zostal_slad = True
                if powod == browser.POWOD_BEZ_PUBLIKACJI:
                    bez_publikacji += 1
                    print(f"  (@{uchwyt} nie ma publikacji — nie ma czego"
                          f" subskrybowac; pomijam bez przerwy i bez zuzycia"
                          f" proby)", flush=True)
                    continue
                za_duzi += 1
                print(f"  (@{uchwyt} przekracza sufit odbiorcow — pomijam bez"
                      f" przerwy i bez zuzycia proby)", flush=True)
                continue
            if wyslij:
                if not przerwa_odczekana:
                    if not rytm("komentarz", "subskrypcje", rytm_stanu):
                        break
                przerwa_odczekana = False
                wynik_profilu = browser.zasubskrybuj(uchwyt, wyslij=True) or {}
                # STRAZNIK PRZY PRZYCISKU ODRZUCIL KONTO (rozmiar zmienil sie
                # miedzy sitem a profilem albo sito sie pomylilo w strone „wpusc"):
                # slot zostaje dla nastepnego, a przerwa rytmu jest juz odczekana.
                if wynik_profilu.get("pominiete"):
                    za_duzi += 1
                    zostal_slad = True
                    przerwa_odczekana = True
                    print(f"  (@{uchwyt}: profil niczego nie przyjal —"
                          f" {wynik_profilu.get('powod') or 'pominiete'}; slot"
                          f" zostaje dla nastepnego)", flush=True)
                    continue
                rytm_stanu["komentarz"] = True
                # PROBA LICZY SIE TAKZE WTEDY, GDY PROFIL ODMOWIL. Weszlismy
                # na cudza strone i dostalismy odpowiedz — to jest zuzyty slot.
                # Powtorka nie grozi: `zasubskrybuj` zapisuje powod, a
                # `kogo_juz_subskrybujemy` czyta go przy nastepnym przebiegu.
                proby += 1
                zostal_slad = True
            else:
                print(f"  (zasubskrybowałbym: {uchwyt})", flush=True)
                proby += 1

        # DZIEN BEZ ANI JEDNEJ PROBY MA POWIEDZIEC DLACZEGO. Bez tego wpisu
        # odsiew zalatalby jedna dziure i otworzyl te sama, co przedtem: blok
        # chodzi, nie wystawia nic i nie zostawia sladu, wiec z zewnatrz
        # wyglada jak blok, ktorego nie ma. Tylko wtedy, gdy nic innego nie
        # zapisalo — jedno zdarzenie ma zostawic jeden slad.
        if wyslij and proby == 0 and z_pamieci and not zostal_slad:
            browser.zapisz_w_dzienniku(
                "subskrypcja_pominieta", udane=True,
                powod="pominietych %d z %d kandydatow: juz ich subskrybujemy"
                      " wedlug dziennika" % (z_pamieci, len(kandydaci)))
        if za_duzi:
            print("  [subskrypcje] %d z %d obejrzanych przekraczalo sufit %s"
                  " odbiorcow%s"
                  % (za_duzi, obejrzani, config.SUBSKRYPCJE_MAX_ODBIORCOW,
                     " — pula nie zawiera kont w naszym rozmiarze" if not proby
                     else ""), flush=True)
        if bez_publikacji:
            print("  [subskrypcje] %d z %d obejrzanych nie mialo publikacji"
                  % (bez_publikacji, obejrzani), flush=True)

    # --- 4. polubienia: najtańszy uczciwy sygnał ------------------------------
    def polubienia() -> None:
        w = browser.polub_w_kanale(na_teraz["lajki"], wyslij=wyslij)
        zrobione["polubienia"] = w.get("polubione", 0)

    # --- 5. restacki: cudza notka plus nasze zdanie ---------------------------
    def restacki() -> None:
        """Podanie dalej trafia do kanału NASZYCH obserwujących i powiadamia
        autora oryginału — za cenę jednego zdania zamiast całej notki.

        Stoi po polubieniach świadomie: polubienie nic nie twierdzi, restack
        stawia nasze nazwisko obok cudzego tekstu. Jeśli dzień się kończy
        i coś ma wypaść, ma wypaść to, co niesie więcej ryzyka.
        """
        ile = na_teraz.get("restacki", 0)
        if not ile:
            print("  budżet na dziś: 0 — pomijam", flush=True)
            return
        # Ten sam limit u autora, co przy komentarzach (`kanal.LimitAutorow`).
        w = browser.restackuj_w_kanale(
            ile, lambda n: stages.ocen_restack(conn, run_id, n), wyslij=wyslij,
            limit_autorow=limit_autorow)
        zrobione["restacki"] = w.get("restackowane", 0)
        if w.get("odmowy"):
            print(f"  odmów: {len(w['odmowy'])} — milczenie jest pełnym wynikiem",
                  flush=True)

    # KOLEJNOSC DECYDUJE O TYM, CO SIE W OGOLE WYDARZY. Zegar przebiegu
    # sprawdzaja bloki od odpowiedzi po subskrypcje; polubienia i restacki nie
    # patrza na niego wcale. Wiec gdy czas sie konczy, wypadaja dokladnie te
    # bloki, ktore sa uczciwe wobec zegara.
    #
    # Obserwowanie stalo za komentarzami — czyli za jedynym blokiem, ktory
    # potrafi zjesc caly budzet czasu (kazdy komentarz to pobranie strony, trzy
    # warianty i sprawdzenie faktow). Skutek zmierzony na dzienniku: przez piec
    # dni ZERO obserwacji przy budzecie 30-44 miesiecznie. Blok nie chodzil
    # w ogole, a nikt tego nie zauwazyl, bo brak wpisu wyglada jak brak okazji.
    #
    # Obserwowanie i subskrypcje ida teraz PRZED komentarze. Sa tanie (jedno
    # wejscie na profil, zero wywolan modelu), maja twardy limit miesieczny,
    # ktorego nie da sie nadrobic pozniej, i to one poszerzaja krag ludzi,
    # do ktorych w ogole mozemy sie potem odezwac.
    # --- 6. kopia listy subskrybentow, gdy sie zestarzala --------------------
    def zalegly_artykul() -> None:
        """Dowozi tekst, ktory zostal na dysku po nieudanej publikacji.

        NIE PISZE NOWEGO ARTYKULU i nie wola modelu ani razu. Bierze plik, za
        ktory `artykul_z_puli` juz zaplacil, i probuje wystawic go jeszcze raz.

        DLACZEGO TU, A NIE PRZEZ `Restart=` W USLUDZE. Zegar artykulu chodzi
        RAZ W TYGODNIU, wiec nieudany wtorek oznaczal tydzien ciszy. Restart
        uslugi puscilby caly przebieg od nowa razem z platnym researchem —
        a rutyna dnia chodzi piec razy dziennie i tekst juz ma.

        PODWOJNEJ PUBLIKACJI NIE MA JAK ZROBIC: `wystaw_artykul` zaczyna od
        `potwierdz_artykul` i przy tekscie juz publicznym oddaje
        `pominiete=True` — wtedy tez kasujemy znacznik.

        NIC TU NIE BLOKUJE. Po wyczerpaniu prob tekst i znacznik ZOSTAJA,
        a alarm krzyczy; petla tylko przestaje sie dobijac.
        """
        zaleg = stages.niewystawiony_artykul()
        if not zaleg:
            print("  brak zaleglego artykulu", flush=True)
            return
        sciezka = str(zaleg["sciezka"])
        if not os.path.exists(sciezka):
            print("  [zalegly] plik zniknal (%s) — kasuje znacznik" % sciezka,
                  flush=True)
            stages.zapomnij_niewystawiony()
            return
        # PO SUFICIE ALARMUJEMY, ALE NIE PRZESTAJEMY PROBOWAC — 9 wrzesnia 2026.
        #
        # Stalo tu `return`: po dwunastu nieudanych probach artykul zostawal
        # na dysku NA ZAWSZE, oplacony i nigdy niewystawiony, a kazdy kolejny
        # przebieg tylko potwierdzal rezygnacje. Polecenie wlasciciela: „ma
        # dzialac za wszelka cene, zadnego blokowania (…) artykulow".
        #
        # Awaria przegladarki bywa PRZEJSCIOWA — inny uklad strony, zerwana
        # sesja, chwilowy blad Substacka. Rezygnacja po dwunastu probach
        # zamieniala usterke godzinowa w trwala strate tekstu.
        #
        # Alarm zostaje i idzie DALEJ przy kazdej probie ponad sufitem, bo o to
        # w nim chodzi: zawiadomic czlowieka. Ale proba idzie takze.
        if int(zaleg.get("proby", 0)) >= config.PROB_ZALEGLEGO_ARTYKULU:
            print("  [zalegly] %d prob i nadal nie wychodzi — alarmuje"
                  " i PROBUJE DALEJ" % zaleg["proby"], flush=True)
            try:
                import alarm
                alarm.wyslij(
                    "artykul-nie-wychodzi",
                    "Artykul nie wychodzi mimo %d prob" % zaleg["proby"],
                    "Plik: %s\nOstatni powod: %s\n\nTekst jest gotowy"
                    " i oplacony. Wystaw go recznie albo zbadaj, dlaczego"
                    " przegladarka go nie przepuszcza."
                    % (sciezka, zaleg.get("powod", "")))
            except Exception as exc:
                print("  (alarm nie poszedl: %s)" % type(exc).__name__,
                      flush=True)
        if not wyslij:
            print("  (wystawilbym zalegly artykul: %s)" % sciezka, flush=True)
            return
        import browser as _br
        wynik = _br.wystaw_artykul(sciezka, wyslij=True)
        if wynik.get("wyslane"):
            print("  [zalegly] DOWIEZIONY: %s" % sciezka, flush=True)
            stages.zapomnij_niewystawiony()
            return
        ile = stages.odnotuj_probe_artykulu(
            str(wynik.get("blad") or "brak potwierdzenia"))
        print("  [zalegly] nadal nie poszedl (proba %d/%d): %s"
              % (ile, config.PROB_ZALEGLEGO_ARTYKULU,
                 str(wynik.get("blad"))[:120]), flush=True)

    def kopia_listy() -> None:
        """Jedyne aktywo, ktorego nie da sie odtworzyc — i jedyne miejsce,
        gdzie wlasciciel musial dotad cos kliknac.

        Czyta z WLASNEGO panelu wlasna sesja, ta sama droga, ktora agent
        wystawia notki. Odmowa nie jest awaria przebiegu: kopia to
        zabezpieczenie, a nie warunek pracy. Gdy sie nie uda, alarm i tak
        krzyknie nastepnego ranka i wtedy zostaje reczny eksport.
        """
        from datetime import datetime, timezone

        katalog = config.DATA_DIR / "kopie"
        kopie = sorted(katalog.glob("subskrybenci-*.csv"))
        if kopie:
            wiek = (datetime.now(timezone.utc)
                    - datetime.fromtimestamp(kopie[-1].stat().st_mtime,
                                             timezone.utc)).days
            if wiek < config.KOPIA_SUBSKRYBENTOW_CO_ILE_DNI:
                print(f"  ostatnia kopia ma {wiek} dni — jeszcze swieza",
                      flush=True)
                return
        if not wyslij:
            print("  (pobralbym liste subskrybentow)", flush=True)
            return
        try:
            import kopia_subskrybentow
            kopia_subskrybentow.main()
        except Exception as exc:
            print(f"  nie zrobilem kopii: {type(exc).__name__}: {exc}"[:160],
                  flush=True)

    # DYSKUSJE PRZED KOMENTARZAMI — zmiana z 6 wrzesnia 2026, po audycie.
    #
    # Kanal z LEPSZYM wynikiem dostawal resztki czasu po kanale z gorszym.
    # Zmierzone na dzienniku systemowym z 7 dni i na dzienniku wlasnym:
    #
    #     blok        uciety na czasie    komentarzy z reakcja
    #     dyskusje    7 razy w 7 dni      31% (n=13 z odczytem)
    #     komentarze  3 razy              16% (n=86)
    #
    # Dyskusje staly szoste z dziewieciu, zaraz PO komentarzach, wiec to one
    # traciły na wyczerpanym czasie przebiegu — dwa razy czesciej niz blok,
    # ktory wypada gorzej.
    #
    # CZEGO TA ZMIANA CELOWO NIE ROBI: nie rusza PRZYDZIALU. Artykuly nadal
    # biora `na_teraz["komentarze"]`, dyskusje `max(1, N // 2)` — bo przewaga
    # dyskusji stoi na TRZYNASTU pozycjach z odczytem i to za malo, zeby na tym
    # przestawiac wolumeny. Ta kolejnosc jest tania i sama te probke powieksza:
    # blok, ktory przestaje byc ucinany, zaczyna produkowac dane do decyzji
    # o przydziale. Wtedy — nie teraz — bedzie o czym rozmawiac.
    #
    # AUDYT CHCIAL WIECEJ i tego NIE zrobilem, bo wlasny pomiar tego nie
    # potwierdzil. Trzy sygnaly wyboru celu, na ktorych stalo zalecenie
    # (malo reakcji pod celem, brak tloku, swiezy cel), wyszly mi plasko:
    # 17% wobec 13%, 22/6/16% niemonotonicznie, 17% zamiast obiecanych 50%.
    #
    # NADWYZKA POD NOTKAMI (19.10.2026) — regula zapisana przed ocena 13.10:
    # komentarze ponizej 75% planu nie z winy Substacka -> wolne miejsca ida pod
    # notki. Bylo 70% w dobach 10-12.10, bo blok artykulow konczyl przebieg
    # z „po 4 rundach: 0 celow" (sito „za stare" i sedzia 0/N), a pod notkami
    # cele byly. Dopiero po E14 (do 19.10): w nim miejsce artykulu przepadalo,
    # zeby rodzaj celu nie zalezal od tego, gdzie akurat byly cele.
    po_artykulach: dict[str, int] = {}

    def komentarze_z_rachunkiem() -> None:
        """`komentarze` i ile ich miejsc zostalo pustych — tylko gdy blok doszedl do konca.

        Wyjatek (padnieta przegladarka, budzet) nie zostawia rachunku, wiec
        awaria nie przenosi sie pod notki; reguly to nie dotyczy.
        """
        przed = zrobione["komentarze"]
        komentarze()
        po_artykulach["wolne"] = max(
            0, przydzial["artykuly"] - (zrobione["komentarze"] - przed))

    def nadwyzka_pod_notkami() -> None:
        """Wolne miejsca spod artykulow — pod notki, w tym samym przebiegu, poza E14."""
        wolne = po_artykulach.get("wolne", 0)
        if przydzial["e14"] or not wolne:
            return
        # Bez dziesieciu minut nie zmiesci sie nawet jeden komentarz z przerwa,
        # a szukanie i ocena celow kosztuja czas i pieniadze juz przed nim.
        if not zostal_czas("nadwyzke pod notkami", 600):
            return
        print("  [nadwyzka] pod artykulami zostalo wolnych miejsc: %d — ida pod notki"
              % wolne, flush=True)
        dyskusje(ile=wolne, nadwyzka=True)

    for nazwa, robota in (("odpowiedzi", odpowiedzi), ("notki", notki), ("notka z zycia", zycie), ("promocja repo", repo),
                          ("obserwowanie", obserwuj), ("subskrypcje", subskrybuj),
                          ("dyskusje", dyskusje), ("komentarze", komentarze_z_rachunkiem),
                          ("dyskusje: nadwyzka", nadwyzka_pod_notkami),
                          ("polubienia", polubienia), ("restacki", restacki),
                          ("zalegly artykul", zalegly_artykul),
                          ("kopia listy", kopia_listy)):
        print(f"\n-- {nazwa} --", flush=True)
        blok(nazwa, robota)

    print("\n== dzień zamknięty ==", flush=True)
    for k, v in zrobione.items():
        print(f"   {k}: {v}", flush=True)
    if not wyslij:
        print("   (tryb sprawdzenia — nic nie poszło w świat)", flush=True)
    alarm.sprawdz_sesje_i_ostrzez()
    return 0


def _sygnal_ma_zostawic_slad() -> None:
    """Zamienia SIGTERM na wyjatek, zeby przebieg zdazyl sie zapisac.

    Systemd konczy przebieg SIGTERM-em po `TimeoutStartSec`. Python nie widzi
    sygnalu jako wyjatku, wiec proces po prostu znikal: `finish_run` sie nie
    wykonywalo i wiersz wisial w bazie jako RUNNING az do kontroli zdrowia,
    nawet trzy godziny. Przez ten czas rozdzielnik dziennej normy nie wiedzial,
    czy przebieg trwa, czy zginal.

    Teraz sygnal podnosi wyjatek, wiec dziala ta sama sciezka co przy kazdej
    innej awarii: status FAILED i powod w notatce. Systemd daje jeszcze
    `TimeoutStopSec` (domyslnie 90 s) przed SIGKILL — na zapisanie jednego
    wiersza to bardzo duzo.
    """
    import signal

    def podnies(numer, _ramka):
        raise KeyboardInterrupt(f"przerwany sygnalem {signal.Signals(numer).name}")

    for s in (signal.SIGTERM, signal.SIGINT):
        try:
            signal.signal(s, podnies)
        except (ValueError, OSError, AttributeError):
            pass          # nie glowny watek albo system bez tego sygnalu


def main() -> int:
    _utf8_stdout()
    _sygnal_ma_zostawic_slad()
    try:
        _zamek = zajmij_zamek()   # trzymany do końca procesu
    except JuzDziala as exc:
        print(f"  {exc}", flush=True)
        return 0
    parser = argparse.ArgumentParser(description="agent-v2 — jeden artykuł do szuflady")
    parser.add_argument("--stop-after", choices=STAGES, help="zatrzymaj się po tym etapie")
    parser.add_argument("--use-cache", action="store_true", help="użyj zapisanych wyników etapów")
    parser.add_argument("--topics", type=int, default=6, help="ile tematów ma zwrócić skaut")
    parser.add_argument("--dzien", action="store_true",
                        help="rutyna dnia: notki, komentarze, odpowiedzi, polubienia")
    parser.add_argument("--wyslij", action="store_true",
                        help="NAPRAWDĘ wystaw treści (domyślnie tylko pokazuje)")
    # OKNO POMIJANE NA JEDEN PRZEBIEG — do OGLADANIA, nie do publikowania.
    #
    # Poza oknem `dzien()` ustawia `na_teraz["notki"] = 0`, wiec przebieg nie
    # pisze ANI JEDNEJ notki — takze bez `--wyslij`. Zeby zobaczyc, co system
    # dzis napisze, trzeba bylo czekac do 10:00 UTC albo grzebac w stalej
    # `OKNO_PUBLIKACJI_ET` i pamietac o cofnieciu. Jedno i drugie jest gorsze
    # od przelacznika.
    #
    # OKNO ZOSTAJE REGULA. Ten przelacznik jest dla czlowieka przy klawiaturze
    # i nie ma go w `nia-agent.service` — timer chodzi jak dotad, wiec notki
    # produkcyjne dalej wychodza wylacznie w godzinach czytelnikow.
    parser.add_argument("--poza-oknem", action="store_true",
                        help="pomiń okno publikacji na TEN przebieg — do "
                             "oglądania notek poza godzinami czytelników")
    args = parser.parse_args()
    # Musi stac PO parse_args (inaczej `args` jeszcze nie istnieje) i PRZED
    # pierwszym dotknieciem bazy — zeby kopia testowa odpadala, zanim
    # cokolwiek zapisze.
    odmow_publikacji_z_kopii(args.wyslij)

    conn = db.connect()
    # PRZEBIEG BEZ --wyslij TO TEST, I MA SIE TAK ZAPISAC.
    #
    # Kolumna `runs.tryb` istniala od dawna i `run.py` jej nie ustawial, wiec
    # KAZDY przebieg szedl jako „produkcja" — takze taki, ktory niczego nie
    # publikuje. Dwa skutki, oba zmierzone 4 wrzesnia 2026, gdy sprawdzalem
    # zmiany na sucho:
    #
    #   * `ile_przebiegow_zostalo` liczy zamkniete przebiegi doby i dzieli
    #     przez nie dzienna norme. Trzy przebiegi sprawdzajace zabraly trzy
    #     z pieciu slotow publikacyjnych — dzien skonczyl sie na dwoch notkach
    #     z dziesieciu zaplanowanych, i NIE byla to wina bramek;
    #   * audyt kosztow rozdziela wydatki po tym samym polu, wiec 1,2 USD
    #     wydane na sprawdzanie liczylo sie do produkcyjnego sufitu dnia.
    #
    # Sprawdzenie ma byc darmowe w obu ksiegach: nie zabiera slotu i nie
    # obciaza budzetu tresci.
    run_id = db.start_run(conn, tryb="produkcja" if args.wyslij else "test")
    stage = "start"

    print(f"== przebieg {run_id} ==", flush=True)
    if args.dzien:
        # `finally` zamykalo przebieg jako DONE takze wtedy, gdy sie wywalil —
        # i tak wlasnie zapisal sie przebieg, ktory padl na `KeyError: notki`.
        # Dwie szkody: statystyka bledow milczala, a rozdzielnik dziennej normy
        # liczyl ten przebieg jako odbyty i chcial wcisnac cala reszte w jeden
        # nastepny. Przerwany przebieg ma byc widoczny jako przerwany.
        try:
            wynik = dzien(conn, run_id, args.wyslij, args.poza_oknem)
        except BaseException as exc:
            db.finish_run(conn, run_id, "FAILED", "dzien",
                          f"{type(exc).__name__}: {exc}"[:500])
            _summary(conn, run_id)
            raise
        db.finish_run(conn, run_id, "DONE", "dzien", "")
        _summary(conn, run_id)
        return wynik
    print(
        f"   baza: {config.DB_PATH}   "
        # OBIE LICZBY, bo `main()` obsluguje oba tory. Po rozdzieleniu sufitow
        # sam `RUN_LIMIT_USD` klamalby na przebiegu artykulu.
        f"sufit przebiegu: {config.RUN_LIMIT_USD} USD"
        f" (artykul: {config.RUN_LIMIT_ARTYKUL_USD})"
        f"{'   TANIO (DeepSeek)' if config.CHEAP_MODE else ''}"
        f"{'   DRY_RUN' if config.DRY_RUN else ''}",
        flush=True,
    )

    # NIE ZACZYNAJ TEGO, CZEGO NIE SKONCZYSZ — ta sama zasada co przy przerwach
    # miedzy dzialaniami. Sufit miesieczny jest egzekwowany PRZED KAZDYM
    # wywolaniem, wiec artykul mogl paść w dowolnym miejscu: po oplaconym
    # researchu i przed napisaniem, albo po napisaniu i przed recenzja.
    # Pieniadze wydane, artykulu nie ma. Skoro znamy koszt calego przebiegu
    # (RUN_LIMIT_USD), umiemy o to zapytac zawczasu.
    if not config.NO_LIMIT:
        from datetime import datetime as _dt, timezone as _tz

        _m = _dt.now(_tz.utc).strftime("%Y-%m")
        _zostalo = config.sufit_miesieczny() - db.spent_usd(conn, _m)
        # SUFIT TORU ARTYKULU, nie ten od notek. Ta kontrola pyta „czy starczy
        # na CALY artykul" — wiec musi pytac o te sama liczbe, ktora go potem
        # zatrzyma. Po rozdzieleniu sufitow zostala tu stara i mowilaby o
        # 1,60 USD, podczas gdy zatrzymanie nastapiloby dopiero przy 2,20.
        if _zostalo < config.RUN_LIMIT_ARTYKUL_USD:
            print(f"   MIESIAC NA WYCZERPANIU: zostalo ${_zostalo:.2f}, a caly "
                  f"artykul to do ${config.RUN_LIMIT_ARTYKUL_USD}. Nie zaczynam — "
                  f"lepiej nie napisac nic niz zaplacic za polowe.", flush=True)
            return _done(conn, run_id, "budzet")

    try:
        stage = "scout"
        topics = cached(stage, lambda: stages.scout(conn, run_id, args.topics), args.use_cache)
        print(f"\n-- tematy ({len(topics)}) --", flush=True)
        for i, topic in enumerate(topics):
            print(f"{i}. {topic.get('title')}", flush=True)
        if args.stop_after == stage:
            return _done(conn, run_id, stage)

        stage = "feasibility"
        assessments = cached(
            stage, lambda: stages.feasibility(conn, run_id, topics), args.use_cache
        )
        # Katy z poprzednich artykulow ida do WYBORU, nie tylko do promptu
        # skauta — patrz `niepowtorzony`.
        topic, verdict = stages.pick_topic(
            topics, assessments, run_id,
            # ARTYKULY *I* NOTKI. Konto ma jednego czytelnika, nie dwoch —
            # notka i artykul o tym samym w jeden dzien to dla niego po prostu
            # dwa razy to samo. 25 sierpnia poszla notka o kenijskich
            # anotatorach, a po poludniu ten sam temat wygral wybor artykulu
            # przy 53% wspolnych rdzeni wobec progu 20%, bo straznik pytal
            # wylacznie o poprzednie artykuly.
            wczesniejsze=(stages.tematy_do_porownania(conn)
                          + stages.ostatnie_notki(1000)))
        print("\n-- odsiew wykonalności --", flush=True)
        for a in assessments:
            mark = "TAK " if a.get("feasible") else "nie "
            print(
                f"  {mark} [{a.get('index')}] pewność={a.get('confidence')}"
                f" źródeł~{a.get('expected_primary_sources')}  {a.get('note', '')[:110]}",
                flush=True,
            )
        print(f"\n>> wybrany temat: {topic.get('title')}", flush=True)
        print(f"   {topic.get('question')}", flush=True)
        print(f"   uzasadnienie: {verdict.get('note', '')}", flush=True)
        if args.stop_after == stage:
            return _done(conn, run_id, stage)

        stage = "discovery"
        recent = db.recent_domains(conn, config.DIVERSITY_LOOKBACK)
        sources = cached(
            stage,
            lambda: stages.discovery(conn, run_id, topic["question"], recent),
            args.use_cache,
        )
        print(f"\n-- znalezione źródła ({len(sources)}) --", flush=True)
        for s in sources:
            print(
                f"  [{s.get('class', '?'):9}] {s.get('host')}"
                f"{'  DLACZEGO' if s.get('answers_why') else ''}"
                f"{'  LICZBY' if s.get('has_numbers') else ''}",
                flush=True,
            )
            print(f"      {s.get('title', '')[:100]}", flush=True)
        primary = sum(1 for s in sources if s.get("class") == "PRIMARY")
        why = sum(1 for s in sources if s.get("answers_why"))
        print(
            f"\n   pierwotnych: {primary}/{config.MIN_PRIMARY_SOURCES}   "
            f"wyjaśniających DLACZEGO: {why}/{config.MIN_WHY_SOURCES}   "
            f"organizacji: {len({s.get('host') for s in sources})}",
            flush=True,
        )
        if args.stop_after == stage:
            return _done(conn, run_id, stage)

        stage = "fetch"
        print("\n-- pobieranie --", flush=True)
        corpus = cached(stage, lambda: stages.fetch(conn, run_id, sources), args.use_cache)
        chars = sum(len(s.get("text", "")) for s in corpus)
        print(
            f"\n   pobrano {len(corpus)}/{len(sources)}   "
            f"{chars} znaków   pierwotnych: "
            f"{sum(1 for s in corpus if s.get('class') == 'PRIMARY')}",
            flush=True,
        )
        # --- druga runda, gdy korpus wyszedl chudy ---------------------------
        # Artykul o SPF poszedl do pisarza z TRZEMA zrodlami z dziesieciu
        # proponowanych. To nie jest wada stylu, tylko wada materialu: cienka
        # karta dowodowa znaczy mniej liczb, slabsze paralele i wiecej miejsc,
        # gdzie pisarz musi dolozyc cos z pamieci — i wlasnie tam wyszedl
        # jedyny fakt bez pokrycia w tym tekscie.
        #
        # Druga dyskoveria kosztuje ~$0,28. Artykul napisany z trzech zrodel
        # kosztuje caly przebieg i wychodzi cienki, wiec to sie oplaca.
        # DRUGA RUNDA TAKZE PRZY BRAKU REKORDOW, nie tylko przy pustym korpusie.
        #
        # Zmierzone na trzynastu przebiegach z jednym wywolaniem dyskoverii:
        # korpus bywa PELNY i jednoczesnie bezwartosciowy. Przebieg z 25
        # wyszukiwaniami oddal dziewiec pobranych zrodel, z czego JEDNO
        # pierwotne; inny siedem, z czego jedno. Warunek liczacy same sztuki
        # tego nie widzi — dziewiec to duzo wiecej niz prog czterech, wiec druga
        # runda nie odpalala sie nigdy, a pisarz dostawal dziewiec tekstow O
        # dokumencie i ani jednego dokumentu.
        pierwotnych = sum(1 for s in corpus if s.get("class") == "PRIMARY")
        za_chudo = len(corpus) < config.MIN_ZRODEL_DO_PISANIA
        bez_rekordow = pierwotnych < config.MIN_PRIMARY_SOURCES
        if za_chudo or bez_rekordow:
            print(f"\n-- druga runda: zrodel {len(corpus)}"
                  f"/{config.MIN_ZRODEL_DO_PISANIA}, pierwotnych"
                  f" {pierwotnych}/{config.MIN_PRIMARY_SOURCES} --", flush=True)
            try:
                juz_mamy = {s.get("host") or s.get("url", "") for s in corpus}
                dodatkowe = [
                    s for s in stages.discovery(conn, run_id, topic["question"],
                                                recent,
                                                tylko_pierwotne=bez_rekordow)
                    if (s.get("host") or s.get("url", "")) not in juz_mamy
                ]
                if dodatkowe:
                    dobrane = stages.fetch(conn, run_id, dodatkowe)
                    corpus = corpus + dobrane
                    print(f"   dobrano {len(dobrane)} z {len(dodatkowe)} nowych"
                          f" — korpus ma teraz {len(corpus)} zrodel", flush=True)
                else:
                    print("   druga runda nie znalazla nowych adresow", flush=True)
            except Exception as exc:
                # Dobieranie jest premia, nie warunkiem. Jego awaria nie moze
                # zabic przebiegu, za ktorego research juz zaplacilismy.
                print(f"  [awaria] druga runda padla ({exc}) — pisze z tego, co jest",
                      flush=True)

        # DOPIERO TERAZ PUSTY KORPUS KONCZY PRZEBIEG, i to jest cala roznica.
        #
        # Wczesniej wyjatek leciał wewnatrz `stages.fetch`, wiec druga runda
        # powyzej byla NIEOSIAGALNA — zabezpieczenie nie dzialalo dokladnie
        # wtedy, gdy bylo najbardziej potrzebne. Przebieg 91 oddal cztery
        # zrodla, same pierwotne, wszystkie padly na blokadzie, i umarl zamiast
        # dobrac inne.
        #
        # Konczymy jawnie i bez wyjatku: research jest oplacony, wiec przebieg
        # ma sie zamknac zapisanym powodem, a nie sladem stosu.
        if not corpus:
            print("\n!! po dwoch rundach korpus jest pusty — nie ma z czego"
                  " pisac. Konce przebieg bez artykulu.", flush=True)
            return _done(conn, run_id, "fetch")

        if args.stop_after == stage:
            return _done(conn, run_id, stage)

        stage = "classify"
        print("\n-- klasyfikacja i wyciąg fragmentów --", flush=True)
        evidence = cached(
            stage,
            lambda: stages.classify(conn, run_id, topic["question"], corpus),
            args.use_cache,
        )
        n_ex = sum(len(s["excerpts"]) for s in evidence)
        n_num = sum(len(s["numbers"]) for s in evidence)
        print(
            f"\n   materiał dowodowy: {len(evidence)} źródeł, {n_ex} fragmentów, "
            f"{n_num} liczb   pierwotnych: "
            f"{sum(1 for s in evidence if s['class'] == 'PRIMARY')}",
            flush=True,
        )
        if args.stop_after == stage:
            return _done(conn, run_id, stage)

        import research
        evidence, dossier = research.deepen(conn, run_id, topic["question"], evidence, corpus)
        pytanie_syntezy = research.synthesis_question(topic["question"], dossier)

        # Od tego miejsca artykuł MUSI powstać. Temat jest wybrany, research
        # zrobiony i opłacony — żaden dalszy etap nie ma prawa zabić przebiegu.
        stage = "synthesis"
        print("\n-- synteza --", flush=True)
        try:
            card = cached(
                stage,
                lambda: stages.synthesis(conn, run_id, pytanie_syntezy, evidence),
                # Stary cache syntezy nie zna nowej dogrywki ani jej dowodow.
                args.use_cache and not config.RESEARCH_ENABLED,
            )
        except PRZERYWAJA:
            # Karta zapasowa ma sens po awarii JEDNEGO wywolania. Przy pustym
            # budzecie zaraz za nia stoi pisarz — najdrozszy etap przebiegu
            # (~0,76 USD) — i wywroci sie na tym samym bledzie. Ta sama oslona
            # stoi w `artykul_z_puli.py`.
            raise
        except Exception as exc:
            print(f"  [awaria] synteza padła ({exc}) — składam kartę z dowodów", flush=True)
            card = stages.fallback_card(topic["question"], evidence)
        research.attach(card, dossier)
        print(f"\n   teza: {card.get('working_thesis', '')}", flush=True)
        print(f"\n   mechanizm: {card.get('main_mechanism', '')[:400]}", flush=True)
        print(f"\n   potwierdzone twierdzenia ({len(card.get('confirmed_claims', []))}):", flush=True)
        for c in card.get("confirmed_claims", []):
            print(f"     • {c.get('claim', '')[:150]}", flush=True)
        print(f"\n   liczby ({len(card.get('citable_numbers', []))}):", flush=True)
        for n in card.get("citable_numbers", []):
            print(f"     • {n.get('value')} — {n.get('means', '')[:110]}", flush=True)
        for label, key in (("niepewne", "uncertain_claims"),
                           ("sprzeczności", "contradictions"),
                           ("czego nie ustalono", "not_established")):
            items = card.get(key) or []
            if items:
                print(f"\n   {label} ({len(items)}):", flush=True)
                for item in items:
                    print(f"     • {str(item)[:150]}", flush=True)
        if args.stop_after == stage:
            return _done(conn, run_id, stage)

        # --- czy jest tu luka, ktora obcy poczuje ----------------------------
        # Bramka stoi PRZED pisarzem, bo po nim byloby za pozno: research
        # oplacony, a artykul i tak martwy. Nic nie blokuje — werdykt DOLOZ
        # wysyla nas do banku po pare, zamiast zatrzymywac przebieg.
        stage = "warto_pisac"
        print("\n-- czy jest tu luka --", flush=True)
        try:
            ocena = stages.warto_pisac(conn, run_id, card)
            wiara = (ocena.get("contradicted_belief") or {}).get("the_belief", "")
            print("   zlamane przekonanie: %s"
                  % ("TAK" if ocena["przekonanie"] else "NIE"), flush=True)
            if wiara:
                print('   czytelnik wierzy: "%s"' % str(wiara)[:120], flush=True)
            print("   filary: %d z 3  (%s)" % (
                ocena["ile_filarow"],
                ", ".join(k for k, v in ocena["filary"].items() if v) or "zaden"),
                flush=True)
            print("   >> %s — %s" % (ocena["werdykt"], ocena["powod"]), flush=True)

            if ocena["werdykt"] == "DOLOZ":
                # TO JEST MOMENT, DLA KTOREGO BANK ISTNIEJE. Temat ma luke, ale
                # za malo materialu, zeby ja rozwinac. Bibliotekarz szuka
                # w zaplaconych resztkach mechanizmu z INNEJ dziedziny —
                # tak wlasnie powstal najlepszy tekst serii.
                print("   szukam pary w banku...", flush=True)
                bank = stages.bank_fragmentow(conn)
                if not bank:
                    print("   bank pusty — pisarz dostaje karte jak jest", flush=True)
                else:
                    grupy = stages.bibliotekarz(conn, run_id, bank).get("groups") or []
                    dolozone = [{"domain": ", ".join(g.get("dziedziny", [])),
                                 "mechanism": g.get("mechanism", ""), "z_banku": True}
                                for g in grupy[:2]]
                    if dolozone:
                        card.setdefault("parallel_mechanisms", []).extend(dolozone)
                        print("   dolozono %d mechanizmow z banku:" % len(dolozone),
                              flush=True)
                        for d in dolozone:
                            print("     • [%s] %s"
                                  % (d["domain"], d["mechanism"][:110]), flush=True)
                    else:
                        print("   bank nie ma pary — pisarz dostaje karte jak jest",
                              flush=True)
            card["ocena_ciekawosci"] = ocena
        except PRZERYWAJA:
            # Budzet albo wylacznik — na wylot, patrz `PRZERYWAJA` na gorze
            # pliku. Gdyby zostalo polkniete tutaj, pisarz ponizej wywrocilby
            # sie na tym samym bledzie, tylko juz pod druga oslona, i tak dalej
            # az do `browser.wystaw_artykul`.
            raise
        except Exception as exc:
            # Bramka jest doradcza. Jej awaria nie moze kosztowac oplaconego
            # researchu — artykul powstaje tak czy owak.
            print("  [awaria] bramka ciekawosci padla (%s) — pisze bez niej" % exc,
                  flush=True)
        if args.stop_after == stage:
            return _done(conn, run_id, stage)

        stage = "write"
        print("\n-- pisanie --", flush=True)
        try:
            glebokosc = str(verdict.get("depth") or "RICH").upper()
            draft = cached(stage,
                           lambda: stages.write(conn, run_id, card, glebokosc),
                           args.use_cache)
        except PRZERYWAJA:
            # POWTORKA NA OPUSIE NIE MA PRAWA RUSZYC PRZY WYCZERPANYM BUDZECIE.
            # Opus jest DROZSZY od tego, co wlasnie padlo, wiec oslona
            # podwajalaby wydatek (~0,76 USD drugi raz) dokladnie w chwili, gdy
            # `llm._preflight` powiedzial, ze pieniedzy nie ma. Przy
            # `KILL_SWITCH=true` powtorka i tak wroci z tym samym
            # `PreflightFailed` — jedno wywolanie po nic i wyjatek na koniec.
            raise
        except Exception as exc:
            # Jedno powtórzenie na Opusie, bo tu ginie cały opłacony research.
            # Opus jest sprawdzonym pisarzem tego potoku; jeśli skonfigurowany
            # model odmówił albo padł, powtórka na nim ma największą szansę.
            print(
                f"  [awaria] pisarz ({config.MODEL_FOR['write']}) padł: {exc}"
                f" — powtarzam na {config.CLAUDE}",
                flush=True,
            )
            config.MODEL_FOR["write"] = config.CLAUDE
            draft = stages.write(conn, run_id, card, glebokosc)
        words = len(draft["body"].split())
        print(f"\n   tytuł: {draft.get('title')}", flush=True)
        print(f"   podtytuł: {draft.get('subtitle', '')}", flush=True)
        # ZAKRES MUSI BYC TEN, KTORY DOSTAL PISARZ. Stalo tu `config.TARGET_WORDS`
        # (1075) i plaski zakres 950-1200 — czyli wartosci sprzed skalowania
        # dlugosci do ilosci materialu. Artykul THIN, napisany poprawnie na 430
        # slow przy celu 420, wypisywal sie jako „430 slow (cel 1075, zakres
        # 950-1200)": wygladal na polowe tego, co mial miec, i przy nadzorze
        # kazalby szukac usterki tam, gdzie jej nie ma.
        dl = config.dlugosc_dla(glebokosc)
        print(
            f"   długość: {words} słów "
            f"(glebokosc {glebokosc or '?'}, cel {dl['cel']}, "
            f"zakres {dl['min']}-{dl['max']})",
            flush=True,
        )
        print(f"   akapit o granicach: {draft.get('limits_paragraph_present')}", flush=True)
        # Czy liczba jest w korpusie, liczy WYŁĄCZNIE gates.py. Stała tu druga
        # implementacja tego samego pytania i natychmiast dała inną odpowiedź
        # (uznała 'E 938' za zmyślone) — to jest ta sama choroba, przez którą
        # przepisujemy starego agenta.
        if args.stop_after == stage:
            return _done(conn, run_id, stage)

        stage = "review"
        print("\n-- recenzja --", flush=True)
        try:
            report = cached(
                stage, lambda: stages.review(conn, run_id, card, draft), args.use_cache
            )
        except PRZERYWAJA:
            # „SZUFLADA" TO ZDANIE NIEPRAWDZIWE NA SCIEZCE `--wyslij`. Ponizej
            # stoi `stages.zweryfikuj` i `browser.wystaw_artykul(path,
            # wyslij=True)`, a `zweryfikuj` przy tym samym bledzie budzetu tez
            # padnie — czyli adnotacja „recenzja niedostepna" ladowalaby
            # w uwagach artykulu, ktory chwile pozniej wychodzi na Substacka
            # bez ani jednej dzialajacej kontroli.
            #
            # Polykamy tu WYLACZNIE awarie samej recenzji: zly JSON, timeout,
            # odmowe jednego wywolania.
            raise
        except Exception as exc:
            # Recenzja nic nie blokuje, więc jej brak też nie może. Artykuł
            # trafia do szuflady z adnotacją, że nie został rozliczony zdanie
            # po zdaniu — właściciel wie, na co patrzy.
            print(f"  [awaria] recenzja padła ({exc}) — zapisuję bez niej", flush=True)
            report = {"sentences": [], "unsupported_facts": [],
                      "summary": f"recenzja niedostępna: {type(exc).__name__}"}
        sentences = report.get("sentences", [])
        counts = {k: sum(1 for s in sentences if s.get("class") == k)
                  for k in ("FACT", "INFERENCE", "PROSE")}
        # SKLADAMY Z DWOCH ZRODEL, NIE Z JEDNEGO. Recenzent klasyfikuje KAZDE
        # zdanie (`supported`) i osobno powtarza te nieoparte w zbiorczej
        # liscie. Czytalismy wylacznie liste — czyli ufali, ze model poprawnie
        # przepisze wlasny wynik w drugie miejsce. Zdanie oznaczone jako
        # nieoparte, ale niepowtorzone, przepadalo bez sladu, i to jest glowny
        # sygnal jakosci faktograficznej calego potoku.
        #
        # Na przebiegu 25 model sie nie pomylil (1 oznaczone, 1 w liscie). To
        # dowod, ze raz nie zawiodl, a nie ze nie zawiedzie — a redundancja
        # miedzy dwoma polami tej samej odpowiedzi jest dokladnie tym, czego
        # kod nie powinien zakladac.
        unsupported = list(report.get("unsupported_facts", []) or [])
        znane = {str(x.get("text", ""))[:60] for x in unsupported}
        dopisane = 0
        for s in sentences:
            if s.get("class") != "FACT" or s.get("supported") is not False:
                continue
            if str(s.get("text", ""))[:60] in znane:
                continue
            unsupported.append({"text": s.get("text", ""),
                                "why": s.get("why", "")})
            dopisane += 1
        if dopisane:
            print(f"   [recenzja] {dopisane} zdań oznaczonych jako nieoparte, "
                  f"których model nie powtórzył w liście zbiorczej — dopisuję",
                  flush=True)
        print(
            f"   zdań: {len(sentences)}   fakty: {counts['FACT']}   "
            f"wnioskowanie: {counts['INFERENCE']}   proza: {counts['PROSE']}",
            flush=True,
        )

        # ZATRZYMANIE PO RECENZJI. `review` i `forma` byly w STAGES, wiec
        # argparse przyjmowal je jako `--stop-after` bez slowa sprzeciwu —
        # a po nich NIE BYLO ani jednego sprawdzenia. `--stop-after review
        # --wyslij` szedl wiec do konca i PUBLIKOWAL. Flaga, ktora ma
        # zatrzymac przed publikacja, a publikuje, jest gorsza od jej braku:
        # brak widac od razu, cicha bezczynnosc dopiero po fakcie.
        if args.stop_after == stage:
            return _done(conn, run_id, stage)

        # Obserwacja formy — osobne wywołanie od recenzji. Recenzent chroni
        # wnioskowanie przed zgłoszeniem (śmiała interpretacja nie jest wadą),
        # a ta bramka liczy m.in. zastrzeżenia; złączone tępiłyby się nawzajem.
        # Jak recenzja: nic nie blokuje, więc jej awaria też nie może.
        stage = "forma"
        try:
            forma = cached(stage, lambda: stages.ocen_forme(conn, run_id, draft),
                           args.use_cache)
            przekonania = forma.get("beliefs") or []
            slow = len(draft["body"].split("## Sources")[0].split())
            print(f"   przekonania czytelnika: {len(przekonania)}"
                  f"   (samo wsparcie: {len(forma.get('support_only') or [])})"
                  f"   jedno co {slow / max(1, len(przekonania)):.0f} słów",
                  flush=True)
            moment = (forma.get("reader_moment") or {}).get("quote", "")
            gdzie = gates.pozycja_w_tekscie(moment, draft["body"])
            print("   przyłapanie czytelnika: %s"
                  % (f"{100 * gdzie:.0f}% głębokości" if gdzie is not None
                     else ("jest, ale nie znalazłem w tekście" if moment else "brak")),
                  flush=True)
        except PRZERYWAJA:
            # Czwarta oslona tej samej klasy. Gdy budzet konczy sie dopiero
            # tutaj (recenzja jeszcze przeszla), polkniecie prowadzi do tej
            # samej publikacji bez sprawdzenia faktow: `stages.zweryfikuj`
            # kilkadziesiat linii nizej jest kolejnym platnym wywolaniem
            # i padnie na tym samym bledzie.
            raise
        except Exception as exc:
            print(f"  [awaria] obserwacja formy padła ({exc}) — idę dalej",
                  flush=True)
            forma = {}

        findings = gates.deterministic_floors(
            draft["body"], card, poprzednie=stages.poprzednie_teksty(pomin_tresc=draft["body"]))
        findings.extend(gates.uwagi_z_formy(forma, draft["body"]))
        # WIEK MATERIALU. Sciezka artykulu nie miala zadnego sprawdzenia daty —
        # patrz `stages.swiezosc_karty`.
        findings.extend(stages.swiezosc_karty(card))
        for item in unsupported:
            findings.append({"gate": "FAKT_BEZ_POKRYCIA", "detail": item.get("text", "")})

        print("\n-- uwagi (nic nie blokuje) --", flush=True)
        if findings:
            for f in findings:
                print(f"   [{f['gate']}] {f['detail'][:160]}", flush=True)
        else:
            print("   czysto — żadna uwaga", flush=True)

        status, blocked_by = gates.verdict(findings)
        notes = [*findings,
                 {"gate": "DLUGOSC", "detail": f"{len(draft['body'].split())} słów"},
                 {"gate": "RECENZJA", "detail": report.get("summary", "")}]
        # Temat wzięty MIMO odrzucenia przez odsiew ma o tym powiedzieć.
        # `pick_topic` ustawiał flagę i pisał w komentarzu, że „zapisuje to
        # w uwagach" — a nie zapisywał: `verdict` żyje dalej tylko po to, by
        # oddać `depth`. Właściciel czytający `.uwagi.md` nie dowiadywał się,
        # że tekst powstał z tematu, którego wykonalność odrzuciła.
        if verdict.get("mimo_odrzucenia"):
            notes.append({
                "gate": "TEMAT_MIMO_ODRZUCENIA",
                "detail": ("żaden temat nie przeszedł odsiewu wykonalności — "
                           "wzięty najlepszy z odrzuconych (pewność %.2f, "
                           "spodziewane źródła %s)"
                           % (float(verdict.get("confidence") or 0),
                              verdict.get("expected_primary_sources"))),
            })
        if args.stop_after == "forma":
            return _done(conn, run_id, "forma")

        # Fragmenty, których artykuł nie zużył, zostają zapisane razem z kartą.
        # Każdy przebieg zbiera ich kilkadziesiąt, a tekst bierze kilka — reszta
        # to gotowe, ocytowane fakty na notki w dni bez artykułu.
        card["unused_evidence"] = [
            {"url": s["url"], "publisher": s.get("publisher"), "excerpts": s["excerpts"],
             "numbers": s["numbers"]}
            for s in evidence
        ]
        # Stopka z data zrodel PRZED zapisem — patrz `stages.wstaw_date_zrodel`.
        draft["body"] = stages.wstaw_date_zrodel(draft["body"], card)
        path = stages.save(conn, run_id, topic, card, draft, status, blocked_by, notes)

        print(f"\n>> {status}" + (f" ({blocked_by})" if blocked_by else ""), flush=True)
        print(f">> zapisano: {path}", flush=True)

        # OKLADKA POWSTAJE Z ARTYKULEM, NIE Z PUBLIKACJA. Stala wczesniej
        # wewnatrz galezi `--wyslij`, wiec kazdy przebieg bez publikacji
        # zapisywal na dysk artykul BEZ okladki, a cala sciezka graficzna
        # sprawdzala sie wylacznie na zywo, za prawdziwe pieniadze i przy
        # prawdziwej publikacji. Dlatego okladka zgubiona przez usterke
        # zapisu wywolan wyszla na jaw dopiero po fakcie: nie bylo ani
        # jednego przebiegu, w ktorym mogla sie zepsuc bezpiecznie.
        #
        # Grafika NIGDY nie zatrzymuje artykulu: brak czterech centow na
        # obrazek nie moze wyrzucic do kosza researchu za czterdziesci.
        stages.grafika(conn, run_id, draft, sciezka_artykulu=path)

        if args.wyslij:
            import browser

            # SPRAWDZENIE FAKTOW PRZED PUBLIKACJA. Do 25 sierpnia artykul
            # jechal do sieci BEZ NIEGO, a notka o nim — z nim.
            #
            # Skad to wiadomo. 25 sierpnia poszedl artykul „The Watermark Was
            # Never a Verdict", oparty na tym, ze kalifornijska SB 942 wymaga
            # znaku wodnego w TEKSCIE. Nastepnego dnia notka promujaca ten sam
            # artykul dostala `zweryfikuj()` i ODPADLA: obowiazki SB 942
            # obejmuja obraz, wideo i dzwiek — slowo „text" zostalo z czesci
            # nakladajacej obowiazki usuniete. Notka za pol centa zlapala blad,
            # ktorego artykul za 76 centow nie mial jak zlapac.
            #
            # DLACZEGO GO NIE BYLO. `gates.verdict` zwraca zawsze „SAVED" —
            # decyzja wlasciciela z 15 sierpnia, sluszna w swiecie, gdzie
            # artykul ladowal jako szkic do przeczytania. Gdy publikacja stala
            # sie automatyczna, „nic nie blokuje" zaczelo znaczyc „nic nie
            # sprawdza". Brama zaprojektowana pod czlowieka w petli przezyla do
            # wersji bez czlowieka.
            #
            # ZAPIS ZOSTAJE, PUBLIKACJA NIE. Artykul jest juz na dysku razem z
            # okladka — research nie przepada i wlasciciel ma co czytac. Blokada
            # dotyczy wylacznie wyjscia na zewnatrz, bo tam blad kosztuje
            # wiarygodnosc, a nie pieniadze.
            #
            # `zweryfikuj` przy wlasnej awarii przepuszcza (patrz jego kod):
            # zepsuta weryfikacja to nie dowod falszu.
            # OBALONE ZDANIE NIE KONCZY PRZEBIEGU — patrz blizniaczy blok w
            # `artykul_z_puli.py`. Stalo tu „do decyzji wlasciciela", czyli
            # czekanie na czlowieka w systemie, ktorego celem jest ZERO zgod
            # czlowieka. Zdjete 1 wrzesnia 2026, w obu sciezkach naraz, zeby
            # nie rozjechaly sie tak, jak juz raz w tej sesji.
            print("\n-- sprawdzenie faktow (log, NIE bramka) --", flush=True)
            # ZNACZNIK USTAWIA WOLAJACY, BO TYLKO ON WIE, CO SPRAWDZAMY.
            # `zweryfikuj` obsluguje notke (`stages.note`), komentarz
            # (`comment_on`) i artykul — dekorator przy niej samej klamalby
            # w dwoch przypadkach na trzy. To jedyne miejsce w `run.py`,
            # w ktorym woła ją sciezka artykulu.
            with db.kanal("artykul"):
                audyt = stages.zweryfikuj(conn, run_id, draft["body"],
                                          draft.get("title", ""))
            if audyt.get("safe_to_post"):
                print("   czysto: %s" % str(audyt.get("verdict", ""))[:150],
                      flush=True)
            else:
                print("   ZASTRZEZENIA (artykul i tak idzie): %s"
                      % str(audyt.get("verdict", ""))[:250], flush=True)
                for c in (audyt.get("claims") or []):
                    if str(c.get("status")) in ("refuted", "outdated",
                                                "unverified"):
                        print("   [%s] %s" % (c.get("status"),
                                              str(c.get("claim"))[:150]),
                              flush=True)

            print("\n-- publikacja --", flush=True)
            wynik = browser.wystaw_artykul(path, wyslij=True)
            print(f">> {'OPUBLIKOWANY' if wynik.get('wyslane') else 'NIE POSZEDŁ'}"
                  f"{'  ' + str(wynik.get('blad')) if wynik.get('blad') else ''}",
                  flush=True)
        return _done(conn, run_id, stage)

    except Exception as exc:
        db.finish_run(conn, run_id, "FAILED", stage, f"{type(exc).__name__}: {exc}"[:500])
        print(f"\n!! stanęło na etapie {stage}: {type(exc).__name__}: {exc}", file=sys.stderr)
        traceback.print_exc()
        _summary(conn, run_id)
        return 1
    finally:
        conn.close()


def _done(conn, run_id: int, stage: str) -> int:
    db.finish_run(conn, run_id, "DONE", stage, f"zatrzymany po etapie {stage}")
    _summary(conn, run_id)
    return 0


def _summary(conn, run_id: int) -> None:
    row = conn.execute(
        "SELECT COALESCE(SUM(cost_usd), 0) AS total, COUNT(*) AS n FROM calls WHERE run_id = ?",
        (run_id,),
    ).fetchone()
    print(f"\n== koszt przebiegu: ${row['total']:.4f} w {row['n']} wywołaniach ==", flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
