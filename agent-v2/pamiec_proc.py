# -*- coding: utf-8 -*-
"""PAMIEC PROCEDURALNA — publiczny haczyk do opcjonalnego, prywatnego modulu (6.12.2026, wlasciciel).

Sam modul lezy w `prywatne/pamiec_proc/` i jest ignorowany przez git: repozytorium bota jest publiczne,
a modul pochodzi z prywatnego projektu badawczego. TEN plik niczego nie implementuje — tylko decyduje,
czy modul wolno zawolac, i przekazuje mu wywolania z potoku artykulu.

ZASADY:
  * `config.PAMIEC_PROC = "off"` (domyslnie) — kazda funkcja wraca od razu, prompt pisarza i przebieg sa
    identyczne jak przed zmiana (test `tests/test_pamiec_proc_haczyk.py` pilnuje tego bajt w bajt);
  * natychmiastowe wylaczenie bez commita i bez wdrozenia: `NIE_PAMIEC_PROC=off` albo plik
    `data/PAMIEC_PROC_STOP`; brak katalogu `prywatne/` tez znaczy „wylaczone";
  * fail-open: kazdy wyjatek modulu jest polykany i drukowany jako `[pamiec_proc] ...`, a artykul idzie
    dalej tak, jakby modulu nie bylo. Budzet i wylacznik (`PRZERYWAJA`) nie przechodza przez ten plik;
  * osobna baza: `data/pamiec_proc/pamiec.db`, nigdy `agent-v2.db` (do tej czyta sie tylko koszt wywolan).
"""
from __future__ import annotations

import os
from typing import Any

import config

TRYBY = ("off", "on", "ab")
_api = None
_blad_importu: str | None = None
# Ustawiane WYLACZNIE przez prywatny program eksperymentu (pary na tej samej karcie).
_WYMUSZONE: dict[str, Any] | None = None


def _log(tekst: str) -> None:
    print("  [pamiec_proc] " + tekst, flush=True)


def tryb() -> str:
    if _WYMUSZONE is not None:
        return str(_WYMUSZONE.get("tryb", "ab"))
    env = (os.environ.get("NIE_PAMIEC_PROC") or "").strip().lower()
    if env in TRYBY:
        wybrany = env
    else:
        wybrany = str(getattr(config, "PAMIEC_PROC", "off")).strip().lower()
    if wybrany not in TRYBY:
        return "off"
    try:
        if (config.DATA_DIR / "PAMIEC_PROC_STOP").exists():
            return "off"
    except Exception:
        return "off"
    return wybrany


def _modul():
    global _api, _blad_importu
    if _api is not None or _blad_importu is not None:
        return _api
    try:
        from prywatne.pamiec_proc import api as _m
        _api = _m
    except Exception as exc:                       # brak katalogu prywatnego = wylaczone
        _blad_importu = "%s: %s" % (type(exc).__name__, exc)
        _log("modul niedostepny (%s) — pamiec wylaczona" % _blad_importu[:120])
    return _api


def aktywny() -> bool:
    return tryb() != "off" and _modul() is not None


def _ramie(run_id: Any) -> str:
    if _WYMUSZONE is not None:
        return str(_WYMUSZONE["ramie"])
    t = tryb()
    if t == "on":
        return "gate"
    import stages
    return "gate" if stages.los_stale("pamiec_proc", run_id) < 0.5 else "off"


def start(conn, run_id, brief, card, wznowiony_z: str | None = None) -> None:
    if not aktywny():
        return
    try:
        w = _WYMUSZONE or {}
        ramie = _ramie(run_id)
        _modul().start(conn=conn, run_id=run_id, data_dir=w.get("katalog", config.DATA_DIR), brief=brief,
                       card=card, mode=tryb(), arm=ramie, learn=bool(w.get("uczy", True)),
                       experiment_id=w.get("eksperyment"), unit=w.get("jednostka"), resumed_from=wznowiony_z,
                       exclude_notes=tuple(w.get("wyklucz") or ()), notes_before=w.get("przed"))
        _log("epizod: ramie %s, tryb %s" % (ramie, tryb()))
    except Exception as exc:
        _log("start padl (%s: %s) — artykul idzie bez pamieci" % (type(exc).__name__, str(exc)[:120]))


def krok(nazwa: str, obserwacja: dict, *, dl: dict | None = None, czas_s: float | None = None,
         info: dict | None = None) -> None:
    if not aktywny():
        return
    try:
        nieudane = _modul().step(nazwa, obserwacja, dl=dl, duration_s=czas_s, info=info)
        if nieudane:
            _log("etap %s NIE przeszedl weryfikacji: %s"
                 % (nazwa, "; ".join(f["text"] for f in nieudane)[:200]))
    except Exception as exc:
        _log("krok %s padl (%s)" % (nazwa, type(exc).__name__))


def punkt(nazwa: str, dane: Any) -> None:
    if not aktywny():
        return
    try:
        _modul().checkpoint(nazwa, dane)
    except Exception as exc:
        _log("punkt kontrolny %s padl (%s)" % (nazwa, type(exc).__name__))


def blok_pisarza(card: dict, glebokosc: str | None) -> str:
    """Blok dopisywany na koncu promptu pisarza. Tryb "off": pusty napis (prompt bez zmian)."""
    if not aktywny():
        return ""
    try:
        blok = _modul().slot(card, glebokosc=glebokosc, jezyk=config.ARTICLE_LANGUAGE)
        return ("\n\n" + blok) if blok else ""
    except Exception as exc:
        _log("blok pamieci padl (%s) — pisarz bez bloku" % type(exc).__name__)
        return ""


def koniec(status: str, **kw) -> dict:
    if not aktywny():
        return {}
    try:
        return _modul().finish(status, jezyk=config.ARTICLE_LANGUAGE, **kw) or {}
    except Exception as exc:
        _log("zamkniecie epizodu padlo (%s)" % type(exc).__name__)
        return {}


def do_wznowienia() -> dict | None:
    """Przerwany artykul do kontynuacji (zweryfikowana karta, ewentualnie szkic), albo None."""
    if not aktywny() or _WYMUSZONE is not None:
        return None
    try:
        return _modul().resumable(config.DATA_DIR)
    except Exception as exc:
        _log("sprawdzenie wznowienia padlo (%s)" % type(exc).__name__)
        return None
