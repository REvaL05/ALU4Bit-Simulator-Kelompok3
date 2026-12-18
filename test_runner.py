"""Run repeatable functional and exhaustive tests for both ALU architectures."""
from pathlib import Path
import csv
import json
from alu_core import simulate, expected_result, OPERATIONS

ROOT = Path(__file__).resolve().parent
VECTOR_FILE = ROOT / "data" / "test_vectors.csv"
OUTPUT_DIR = ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def load_vectors():
    with VECTOR_FILE.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def run_explicit_tests():
    rows = []
    counts = {"baseline": {"passed": 0, "failed": 0}, "proposed": {"passed": 0, "failed": 0}}
    for vector in load_vectors():
        a = int(vector["A"])
        b = int(vector["B"])
        expected_y = int(vector["expected_Y"])
        expected_c = int(vector["expected_C"])
        for architecture in ("baseline", "proposed"):
            result = simulate(a, b, vector["operation"], architecture)
            passed = result.y == expected_y and result.c == expected_c
            counts[architecture]["passed" if passed else "failed"] += 1
            rows.append({
                "test_id": vector["test_id"],
                "workload": vector["workload"],
                "description": vector["description"],
                "architecture": architecture,
                "operation": vector["operation"],
                "A": a,
                "B": b,
                "expected_Y": expected_y,
                "actual_Y": result.y,
                "expected_C": expected_c,
                "actual_C": result.c,
                "status": "PASS" if passed else "FAIL"
            })
    return rows, counts


def run_exhaustive_tests():
    counts = {"baseline": {"passed": 0, "failed": 0}, "proposed": {"passed": 0, "failed": 0}}
    first_failures = []
    for architecture in ("baseline", "proposed"):
        for operation in OPERATIONS:
            for a in range(16):
                for b in range(16):
                    expected_y, expected_c = expected_result(a, b, operation)
                    result = simulate(a, b, operation, architecture)
                    passed = result.y == expected_y and result.c == expected_c
                    counts[architecture]["passed" if passed else "failed"] += 1
                    if not passed and len(first_failures) < 20:
                        first_failures.append({
                            "architecture": architecture, "operation": operation,
                            "A": a, "B": b, "expected_Y": expected_y,
                            "actual_Y": result.y, "expected_C": expected_c,
                            "actual_C": result.c
                        })
    return counts, first_failures


def run_all_tests():
    explicit_rows, explicit_counts = run_explicit_tests()
    exhaustive_counts, failures = run_exhaustive_tests()

    with (OUTPUT_DIR / "test_results.csv").open("w", newline="", encoding="utf-8-sig") as f:
        fields = list(explicit_rows[0].keys())
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(explicit_rows)

    summary = {
        "project": "ALU 4-bit - Kelompok 3",
        "explicit_scenarios_per_architecture": len(load_vectors()),
        "explicit_test_results": explicit_counts,
        "exhaustive_combinations_per_architecture": 4 * 16 * 16,
        "exhaustive_test_results": exhaustive_counts,
        "first_failures": failures,
        "overall_status": "PASS" if not failures and all(
            v["failed"] == 0 for group in (explicit_counts, exhaustive_counts)
            for v in group.values()
        ) else "FAIL"
    }
    (OUTPUT_DIR / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return summary


if __name__ == "__main__":
    summary = run_all_tests()
    print("HASIL VERIFIKASI ALU 4-BIT")
    print("=" * 38)
    print("Status keseluruhan:", summary["overall_status"])
    for arch in ("baseline", "proposed"):
        e = summary["explicit_test_results"][arch]
        x = summary["exhaustive_test_results"][arch]
        print(f"{arch.upper()}: skenario eksplisit {e['passed']}/{e['passed']+e['failed']} PASS; "
              f"uji exhaustive {x['passed']}/{x['passed']+x['failed']} PASS")
    print("File hasil: outputs/test_results.csv dan outputs/summary.json")
