#!/usr/bin/env python3
"""Porównaj sąsiadujące pary A/B z pliku JSONL. Nie uruchamiaj mierzonej operacji."""
import argparse
import json
import math
import sys
from pathlib import Path
from statistics import median


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(items):
    result = {}
    for key, value in items:
        require(key not in result, f"Powtórzony klucz {key!r}")
        result[key] = value
    return result


def number(value):
    return type(value) in (float, int) and math.isfinite(value) and value >= 0


def label(value):
    return isinstance(value, str) and bool(value.strip())


def validate(row):
    require(isinstance(row, dict), "Oczekuję obiektu JSON")
    require(row.get("wariant") in ("A", "B"), "Wariant musi być A albo B")
    require(label(row.get("para")) and label(row.get("warunki")), "Brak tekstu w para lub warunki")
    require(type(row.get("ok")) is bool, "Podaj ok jako true/false")
    require(number(row.get("ms")) and row["ms"] > 0, "ms musi być dodatnią, skończoną liczbą")
    checks = row.get("kontrole")
    require(isinstance(checks, dict) and checks and all(label(k) and type(v) is bool for k, v in checks.items()),
            "Podaj niepuste kontrole z wynikami true/false")
    if row["ok"]:
        require(label(row.get("wynik")), "Brak tożsamości sprawdzonego wyniku")
    if "pierwszy_ms" in row:
        require(number(row["pierwszy_ms"]) and row["pierwszy_ms"] <= row["ms"], "Błędny pierwszy_ms")
    for field in ("etapy_ms", "zasoby"):
        values = row.get(field, {})
        require(isinstance(values, dict) and all(label(k) and number(v) for k, v in values.items()),
                f"Błędne {field}")
    require(all(v <= row["ms"] for v in row.get("etapy_ms", {}).values()), "Etap dłuższy niż czas całkowity")


def read(lines):
    rows = []
    for line_no, line in enumerate(lines, 1):
        if line.strip():
            try:
                row = json.loads(line, object_pairs_hook=unique)
                validate(row)
            except (ValueError, OverflowError) as error:
                raise ValueError(f"Wiersz {line_no}. {error}") from None
            rows.append(row)
    require(rows and len(rows) % 2 == 0, "Brak pełnych par. Uwzględnij też nieudane próby")
    groups, seen = {}, set()
    for i in range(0, len(rows), 2):
        a, b = rows[i:i+2]
        pair = a["para"]
        require(pair == b["para"] and pair not in seen, f"Para {pair} powtórzona albo niekompletna")
        seen.add(pair)
        order = a["wariant"] + b["wariant"]
        require(order in ("AB", "BA"), f"Para {pair} wymaga A i B")
        require(a["warunki"] == b["warunki"], f"Para {pair} łączy różne warunki")
        if order == "BA":
            a, b = b, a
        groups.setdefault(a["warunki"], []).append((a, b, order))
    return groups


def summary(values):
    result = {"mediana": median(values), "min": min(values), "max": max(values)}
    if len(values) >= 10:
        result["p90"] = sorted(values)[math.ceil(.9 * len(values)) - 1]
    return result


def stats(pairs, get):
    av, bv = zip(*[(get(a), get(b)) for a, b, _ in pairs])
    deltas = [a-b for a, b in zip(av, bv)]
    return {"A": summary(av), "B": summary(bv), "zysk_mediany_par": median(deltas),
            "szybsze_B": sum(d > 0 for d in deltas),
            "iloraz_median": median(av)/median(bv) if median(bv) else None}


def compare(pairs, goal=None, minimum=0):
    report = {"pary": len(pairs), "nieudane": {"A": 0, "B": 0}}
    errors = []
    template = pairs[0][0]
    for a, b, order in pairs:
        for row in (a, b):
            where = row["para"] + "/" + row["wariant"]
            failed = [k for k, ok in row["kontrole"].items() if not ok]
            if not row["ok"] or failed:
                report["nieudane"][row["wariant"]] += 1
                errors.append(f"{where} niepowodzenie " + ", ".join(failed))
            if row["ok"]:
                for key in ("kontrole", "etapy_ms", "zasoby"):
                    if set(row.get(key, {})) != set(template.get(key, {})):
                        errors.append(f"{where} zmienił się zestaw {key}")
                if ("pierwszy_ms" in row) != ("pierwszy_ms" in template):
                    errors.append(f"{where} brakuje porównywalnego czasu do pierwszej odpowiedzi")
        if a["ok"] and b["ok"] and a["wynik"] != b["wynik"]:
            errors.append(f"{a['para']} różne wyniki A i B")
    if errors:
        return dict(report, ocena="odrzucone", powody=errors)

    total = stats(pairs, lambda r: r["ms"])
    delta = {order: [a["ms"]-b["ms"] for a, b, o in pairs if o == order] for order in ["AB", "BA"]}
    report.update(całość_ms=total, zysk_ms_wg_kolejności={o: summary(v) for o, v in delta.items() if v},
                  wolniejsze_lub_równe=[a["para"] for a, b, _ in pairs if a["ms"] <= b["ms"]])
    warnings = []
    if len(pairs) < 3:
        warnings.append("Za mało par do wniosku. Zbierz co najmniej trzy")
    if not all(delta.values()):
        warnings.append("Brakuje odwrotnej kolejności AB lub BA")
    elif any(median(v) <= 0 for v in delta.values()):
        warnings.append("Zysk nie utrzymuje się w obu kolejnościach")
    if total["szybsze_B"] * 3 < len(pairs) * 2:
        warnings.append("Mniej niż dwie trzecie par z poprawą")
    if total["B"].get("p90", 0) > total["A"].get("p90", 0):
        warnings.append("Wolniejsze p90 całości")
    if total["B"]["max"] > total["A"]["max"]:
        warnings.append("Najwolniejsza próba B trwała dłużej niż najwolniejsza A")
    if len(pairs) >= 3:
        best = max(pairs, key=lambda p: p[0]["ms"] - p[1]["ms"])
        rest = stats([p for p in pairs if p is not best], lambda r: r["ms"])
        report["bez_największego_zysku"] = {"pominięta_para": best[0]["para"],
                                             "iloraz_median": rest["iloraz_median"],
                                             "mediana_różnic_ms": rest["zysk_mediany_par"]}
        if rest["iloraz_median"] <= 1 or rest["zysk_mediany_par"] <= 0:
            warnings.append("Wniosek o poprawie zależy od jednej pary")
        elif goal and rest["iloraz_median"] < goal <= total["iloraz_median"]:
            warnings.append("Osiągnięcie celu zależy od jednej pary")
    if "pierwszy_ms" in template:
        first = stats(pairs, lambda r: r["pierwszy_ms"])
        report["pierwszy_ms"] = first
        if first["B"]["mediana"] > first["A"]["mediana"]:
            warnings.append("Późniejsza pierwsza odpowiedź")
    for field in ("etapy_ms", "zasoby"):
        if template.get(field):
            report[field] = {key: stats(pairs, lambda r: r[field][key]) for key in template[field]}
    for key, values in report.get("zasoby", {}).items():
        if values["B"]["mediana"] > values["A"]["mediana"]:
            warnings.append(f"Wzrósł koszt {key}")
    if goal is not None:
        report["cel_x"] = goal
        report["cel_w_próbce"] = total["iloraz_median"] >= goal
        report["budżet_ms"] = total["A"]["mediana"] / goal
        report["brakuje_ms"] = max(0, total["B"]["mediana"] - report["budżet_ms"])
    for key, values in report.get("etapy_ms", {}).items():
        # Optymistycznie odejmij cały etap od rzeczywistego czasu danej próby.
        # Przy nakładaniu się prac faktyczny zysk może być znacznie mniejszy.
        floor = median(b["ms"] - b["etapy_ms"][key] for _, b, _ in pairs)
        values["minimum_B_bez_etapu_ms"] = floor
        if goal:
            values["sam_etap_nie_wystarczy"] = floor > report["budżet_ms"]
    if total["iloraz_median"] <= 1 or total["zysk_mediany_par"] <= 0:
        verdict = "brak_zysku"
    elif total["zysk_mediany_par"] < minimum:
        verdict = "poniżej_progu"
    elif warnings:
        verdict = "do_sprawdzenia"
    else:
        verdict = "zysk_w_próbce"
    return dict(report, ocena=verdict, ostrzeżenia=warnings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plik", type=Path, help="JSONL w kolejności pomiaru, dwie linie na parę")
    parser.add_argument("--cel", type=float, help="oczekiwany mnożnik całego procesu")
    parser.add_argument("--minimum-ms", type=float, default=0, help="próg mediany oszczędności w parach")
    args = parser.parse_args()
    try:
        require(number(args.minimum_ms) and (args.cel is None or number(args.cel) and args.cel >= 1),
                "Niepoprawny cel lub próg")
        with args.plik.open(encoding="utf-8") as file:
            groups = read(file)
        output = {k: compare(v, args.cel, args.minimum_ms) for k, v in groups.items()}
        print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))
        return 1 if any(g["ocena"] == "odrzucone" for g in output.values()) else 0
    except (ValueError, OSError, OverflowError) as error:
        print(f"Błąd pomiaru. {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
