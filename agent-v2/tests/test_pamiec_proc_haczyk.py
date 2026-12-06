# -*- coding: utf-8 -*-
"""Haczyk pamieci proceduralnej (`pamiec_proc.py`, 6.12.2026).

Pilnuje czterech rzeczy:
  1. tryb "off" (domyslny) nie zmienia promptu pisarza ani przebiegu — prompt jest identyczny jak bez haczyka;
  2. natychmiastowe wylaczniki dzialaja: `NIE_PAMIEC_PROC=off`, plik `data/PAMIEC_PROC_STOP`, brak modulu;
  3. fail-open: awaria modulu nie zatrzymuje artykulu, pisarz dostaje prompt bez bloku;
  4. prywatny katalog `prywatne/` jest ignorowany przez git, a zaden sledzony plik go nie zawiera ani nie importuje
     (poza samym haczykiem) — repozytorium jest publiczne.

Uruchomienie (z katalogu nad agent-v2): `PYTHONIOENCODING=utf-8 NIA_TRYB=test python agent-v2/tests/test_pamiec_proc_haczyk.py`
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import types

sys.path.insert(0, "agent-v2")
import config  # noqa: E402

config.uzyj_katalogu_danych(pathlib.Path(tempfile.mkdtemp()))

import llm  # noqa: E402
import stages  # noqa: E402
import pamiec_proc  # noqa: E402

zdane = oblane = 0


def sprawdz(nazwa, warunek, szczegol=""):
    global zdane, oblane
    if warunek:
        zdane += 1
        print("  OK    %s" % nazwa)
    else:
        oblane += 1
        print("  BLAD  %s   %s" % (nazwa, str(szczegol)[:600]))


PROMPTY = []


def atrapa(purpose, system, prompt, conn=None, run_id=None, **k):
    PROMPTY.append(prompt)
    return json.dumps({"title": "T", "subtitle": "s", "body": "tekst " * 50})


llm.call = atrapa
KARTA = {"working_thesis": "Teza.", "confirmed_claims": [{"claim": "c"}], "citable_numbers": []}


def prompt_pisarza():
    PROMPTY.clear()
    stages.write(None, 1, dict(KARTA), "THIN")
    return PROMPTY[-1]


# 1. "off" = bez haczyka ---------------------------------------------------------------
config.PAMIEC_PROC = "off"
os.environ.pop("NIE_PAMIEC_PROC", None)
sprawdz("domyslny tryb w config to off", config.PAMIEC_PROC == "off")
sprawdz("off: nieaktywny, pusty blok, brak wznowienia",
        not pamiec_proc.aktywny() and pamiec_proc.blok_pisarza(KARTA, "THIN") == ""
        and pamiec_proc.do_wznowienia() is None)
z_haczykiem = prompt_pisarza()
prawdziwy = sys.modules["pamiec_proc"]
sys.modules["pamiec_proc"] = types.SimpleNamespace(blok_pisarza=lambda *a, **k: "")
try:
    bez_haczyka = prompt_pisarza()
finally:
    sys.modules["pamiec_proc"] = prawdziwy
sprawdz("off: prompt pisarza identyczny jak bez haczyka", z_haczykiem == bez_haczyka)

# 2. wylaczniki ---------------------------------------------------------------------------
config.PAMIEC_PROC = "on"
os.environ["NIE_PAMIEC_PROC"] = "off"
sprawdz("NIE_PAMIEC_PROC=off wygrywa z config", pamiec_proc.tryb() == "off")
os.environ.pop("NIE_PAMIEC_PROC")
(config.DATA_DIR / "PAMIEC_PROC_STOP").write_text("stop", encoding="utf-8")
sprawdz("plik PAMIEC_PROC_STOP wylacza", pamiec_proc.tryb() == "off")
(config.DATA_DIR / "PAMIEC_PROC_STOP").unlink()
config.PAMIEC_PROC = "cos-dziwnego"
sprawdz("nieznany tryb = off", pamiec_proc.tryb() == "off")
config.PAMIEC_PROC = "on"
_stare = (pamiec_proc._api, pamiec_proc._blad_importu)
pamiec_proc._api, pamiec_proc._blad_importu = None, "ModuleNotFoundError: symulacja"
sprawdz("brak prywatnego modulu = nieaktywny", not pamiec_proc.aktywny())

# 3. fail-open ------------------------------------------------------------------------------


class _Padajacy:
    def __getattr__(self, nazwa):
        def pada(*a, **k):
            raise RuntimeError("awaria modulu")
        return pada


pamiec_proc._api, pamiec_proc._blad_importu = _Padajacy(), None
sprawdz("awaria modulu: pusty blok, pisarz dziala", pamiec_proc.blok_pisarza(KARTA, "THIN") == ""
        and prompt_pisarza() == bez_haczyka)
pamiec_proc.start(None, 1, {}, KARTA)
pamiec_proc.krok("pisanie", {})
pamiec_proc.punkt("draft", {})
sprawdz("awaria modulu: start/krok/punkt/koniec nie rzucaja", pamiec_proc.koniec("ok") == {}
        and pamiec_proc.do_wznowienia() is None)
pamiec_proc._api, pamiec_proc._blad_importu = _stare
config.PAMIEC_PROC = "off"

# 4. prywatnosc ------------------------------------------------------------------------------
korzen = pathlib.Path("agent-v2").resolve().parent
try:
    ign = subprocess.run(["git", "check-ignore", "-q", "agent-v2/prywatne/pamiec_proc/x.py"], cwd=korzen)
    sprawdz("prywatne/ jest ignorowane przez git", ign.returncode == 0, ign.returncode)
    sledzone = subprocess.run(["git", "ls-files", "agent-v2"], cwd=korzen, capture_output=True,
                              text=True).stdout.split()
    sprawdz("zaden plik z prywatne/ nie jest sledzony", not [p for p in sledzone if "/prywatne/" in p])
    importy = []
    for p in sledzone:
        if p.endswith(".py") and p not in ("agent-v2/pamiec_proc.py", "agent-v2/tests/test_pamiec_proc_haczyk.py"):
            try:
                if re.search(r"(from|import)\s+prywatne\b",
                             (korzen / p).read_text(encoding="utf-8", errors="replace")):
                    importy.append(p)
            except OSError:
                pass
    sprawdz("tylko haczyk siega do prywatne/", not importy, importy)
    try:
        from prywatne.pamiec_proc import rdzen as _r
        znaczniki = [_r.CORE_VERSION, _r.FROZEN_SOURCE["commit"], _r.FROZEN_SOURCE["sha256"]]
        wyciek = []
        for p in sledzone:
            try:
                t = (korzen / p).read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if any(z in t for z in znaczniki):
                wyciek.append(p)
        sprawdz("zaden sledzony plik nie zawiera znacznikow prywatnego modulu", not wyciek, wyciek)
    except ImportError:
        print("  (prywatny modul nieobecny — sprawdzenie znacznikow pominiete)")
except FileNotFoundError:
    print("  (brak git — sprawdzenia prywatnosci pominiete)")

print("\nzdane: %d, oblane: %d" % (zdane, oblane))
sys.exit(1 if oblane else 0)
