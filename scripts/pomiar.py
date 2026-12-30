#!/usr/bin/env python3
"""Pomiar pojedynczego wykonania. Nie uruchamia ani nie ponawia zewnętrznych poleceń."""
from contextlib import contextmanager
import json
import os
from time import perf_counter_ns

from porownaj import validate


class Pomiar:
    def __init__(self, path, para, wariant, warunki):
        self.path = path
        self.row = dict(para=para, wariant=wariant, warunki=warunki, ok=False,
                        kontrole={"potwierdzono_wynik": False}, etapy_ms={}, zasoby={})
        validate(dict(self.row, ms=1))
        self.start = None

    def __enter__(self):
        if self.start is not None:
            raise RuntimeError("Nowa próba wymaga nowego pomiaru")
        self.start = perf_counter_ns()
        return self

    def pierwszy(self):
        self.row.setdefault("pierwszy_ms", (perf_counter_ns()-self.start)/1e6)

    @contextmanager
    def etap(self, nazwa):
        if nazwa in self.row["etapy_ms"]:
            raise ValueError("Każdy odcinek musi mieć własną nazwę")
        self.row["etapy_ms"][nazwa] = None
        start = perf_counter_ns()
        try:
            yield
        finally:
            self.row["etapy_ms"][nazwa] = (perf_counter_ns()-start)/1e6

    def wynik(self, identyfikator, *, kontrole, zasoby=None):
        if "wynik" in self.row:
            raise RuntimeError("Wynik już zapisano")
        candidate = dict(self.row, wynik=identyfikator, kontrole=kontrole, zasoby={} if zasoby is None else zasoby, ok=True)
        validate(dict(candidate, ms=max(1, (perf_counter_ns()-self.start)/1e6), etapy_ms={}))
        self.row.update(candidate, ok=all(kontrole.values()), kontrole=kontrole.copy(), zasoby=candidate["zasoby"].copy())

    def __exit__(self, kind, value, trace):
        self.row["ms"] = (perf_counter_ns()-self.start)/1e6
        if kind is not None:
            self.row["ok"] = False
        validate(self.row)
        data = (json.dumps(self.row, ensure_ascii=False, allow_nan=False) + "\n").encode()
        # Jedna próba, jeden dopisek do lokalnego dziennika. Bez argumentów polecenia i wyjścia.
        fd = os.open(self.path, os.O_APPEND | os.O_CREAT | os.O_WRONLY | getattr(os, "O_NOFOLLOW", 0), 0o600)
        try:
            if os.write(fd, data) != len(data):
                raise OSError("Niepełny zapis pomiaru")
        finally:
            os.close(fd)
        if kind is None and not self.row["ok"]:
            raise RuntimeError("Próba nie przeszła kontroli wyniku")
