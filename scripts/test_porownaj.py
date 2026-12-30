#!/usr/bin/env python3
import json
from pathlib import Path
import tempfile
import unittest

from pomiar import Pomiar
from porownaj import compare, read


def row(pair, variant, ms=200, **extra):
    return dict(dict(para=str(pair), wariant=variant, warunki="Maszyna/start", wynik="plik-v4",
                     kontrole={"treść": True, "zamknięcie": True}, ms=ms, ok=True), **extra)


def data(count=4):
    return [row(i, variant, 200 if variant == "A" else 85)
            for i in range(count) for variant in ("AB" if i % 2 == 0 else "BA")]


def analyze(rows, **kw):
    groups = read(map(json.dumps, rows))
    return compare(groups["Maszyna/start"], **kw)


class Porownanie(unittest.TestCase):
    def test_two_orders_and_threshold(self):
        r = analyze(data(), goal=10)
        self.assertEqual(r["ocena"], "zysk_w_próbce")
        self.assertEqual(r["całość_ms"]["szybsze_B"], 4)
        self.assertFalse(r["cel_w_próbce"])
        self.assertEqual(analyze(data(), minimum=150)["ocena"], "poniżej_progu")

    def test_warm_and_cold(self):
        rows = data()
        rows[1]["warunki"] = "Maszyna/warm"
        with self.assertRaises(ValueError):
            analyze(rows)
        rows[0]["warunki"] = "Maszyna/warm"
        self.assertEqual(len(read(map(json.dumps, rows))), 2)

    def test_failures_and_lost_controls_block_claim(self):
        for bad in (dict(ok=False), dict(wynik="inny-plik"), dict(kontrole={"treść": False}),
                    dict(kontrole={"treść": True}), dict(zasoby={"API": 5})):
            rows = data()
            rows[1].update(bad)
            result = analyze(rows)
            self.assertEqual(result["ocena"], "odrzucone")
            self.assertNotIn("całość_ms", result)

    def test_does_not_throw_away_long_tail_or_average_shuffled_ratios(self):
        rows = data(10)
        rows[1]["ms"] = rows[2]["ms"] = 1200
        result = analyze(rows)
        self.assertEqual(result["całość_ms"]["B"]["p90"], 1200)
        self.assertEqual(result["ocena"], "do_sprawdzenia")
        self.assertEqual(result["wolniejsze_lub_równe"], ["0", "1"])

    def test_partial_win_is_not_total_win(self):
        rows = data()
        for r in rows:
            a = r["wariant"] == "A"
            r.update(ms=300 if a else 310, pierwszy_ms=250 if a else 2, etapy_ms={"API": 100 if a else 1})
        r = analyze(rows)
        self.assertEqual(r["ocena"], "brak_zysku")
        self.assertEqual(r["etapy_ms"]["API"]["iloraz_median"], 100)

    def test_single_slow_case_does_not_disappear_behind_a_good_median(self):
        rows = data()
        rows[1]["ms"] = 1100
        self.assertEqual(analyze(rows)["ocena"], "do_sprawdzenia")

    def test_goal_depends_on_best_pair(self):
        rows = data(3)
        for r in rows:
            if r["wariant"] == "B":
                r["ms"] = [20, 85, 145][int(r["para"])]
        result = analyze(rows, goal=2)
        self.assertTrue(result["cel_w_próbce"])
        self.assertLess(result["bez_największego_zysku"]["iloraz_median"], 2)
        self.assertEqual(result["ocena"], "do_sprawdzenia")

    def test_stage_bound_uses_corresponding_times_even_for_overlapping_stages(self):
        rows = data(3)
        for r in rows:
            i = int(r["para"])
            if r["wariant"] == "B":
                r["ms"] = [52, 94, 90][i]
            r["etapy_ms"] = {"wczytanie": [11, 80, 5][i], "drugi": r["ms"]}
        result = analyze(rows, goal=10)
        self.assertEqual(result["budżet_ms"], 20)
        self.assertEqual(result["brakuje_ms"], 70)
        self.assertEqual(result["etapy_ms"]["wczytanie"]["minimum_B_bez_etapu_ms"], 41)
        self.assertTrue(result["etapy_ms"]["wczytanie"]["sam_etap_nie_wystarczy"])
        self.assertFalse(result["etapy_ms"]["drugi"]["sam_etap_nie_wystarczy"])

    def test_reverse_order_can_disprove_result(self):
        for rows in (data(1), data()):
            if len(rows) > 2:
                for i in (2, 6):
                    rows[i]["ms"] = 225
            self.assertEqual(analyze(rows)["ocena"], "do_sprawdzenia")
        rows = [r for pair in range(4) for r in (row(pair, "A"), row(pair, "B", 50))]
        self.assertEqual(analyze(rows)["ocena"], "do_sprawdzenia")

    def test_earlier_wait_and_cost_regressions(self):
        rows = data()
        for r in rows:
            x = 1 if r["wariant"] == "A" else 4
            r.update(pierwszy_ms=x, zasoby={"wywołania": x})
        self.assertEqual(len(analyze(rows)["ostrzeżenia"]), 2)

    def test_invalid_input(self):
        for bad in (dict(ms=-1), dict(ms=0), dict(ms=True), dict(ms=float("nan")), dict(ms=float("inf")),
                    dict(ok="true"), dict(wynik="  "), dict(kontrole={}), dict(kontrole={"jakość": 1}),
                    dict(pierwszy_ms=1000), dict(etapy_ms={"API": 201}), dict(wariant="B")):
            rows = data()
            rows[0].update(bad)
            with self.assertRaises(ValueError, msg=bad):
                analyze(rows)
        for incomplete in ([], data()[:-1], data()+data()):
            with self.assertRaises(ValueError):
                analyze(incomplete)
        with self.assertRaisesRegex(ValueError, "Powtórzony"):
            read(['{"ms":40,"ms":10}'])


class Rejestrator(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)/"pary.jsonl"

    def test_end_to_end(self):
        for v in ("B", "A"):
            with Pomiar(self.path, "1", v, "mały") as p:
                with p.etap("odczyt"):
                    output = sum(range(1000))
                p.pierwszy()
                p.wynik(str(output), kontrole={"suma": output == 499500})
        r = compare(read(self.path.read_text().splitlines())["mały"])
        self.assertEqual(r["pary"], 1)
        self.assertIn("odczyt", r["etapy_ms"])
        self.assertIn("BA", r["zysk_ms_wg_kolejności"])

    def test_failed_attempts_stay_in_log_without_private_data(self):
        with self.assertRaisesRegex(OSError, "prywatny"):
            with Pomiar(self.path, "x", "A", "zimny") as p:
                p.wynik("test", kontrole={"treść": True})
                raise OSError("prywatny komunikat")
        with self.assertRaises(RuntimeError):
            with Pomiar(self.path, "x", "B", "zimny"):
                pass
        self.assertNotIn("prywatny", self.path.read_text())
        r = compare(read(self.path.read_text().splitlines())["zimny"])
        self.assertEqual(r["nieudane"], {"A": 1, "B": 1})
        self.assertEqual(r["ocena"], "odrzucone")

    def test_false_check_and_duplicate_stage_fail(self):
        with self.assertRaises(RuntimeError):
            with Pomiar(self.path, "x", "A", "case") as p:
                p.wynik("test", kontrole={"wynik": False})
        with self.assertRaises(ValueError):
            with Pomiar(self.path, "x", "B", "case") as p:
                with p.etap("jedna"):
                    with p.etap("jedna"):
                        pass
        self.assertEqual(len(self.path.read_text().splitlines()), 2)


if __name__ == "__main__":
    unittest.main()
