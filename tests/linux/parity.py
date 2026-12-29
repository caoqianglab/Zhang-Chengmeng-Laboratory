"""Check all 40 synthetic Methods responses across the Windows baseline and local hosts.

Run as python -B tests/linux/parity.py [--archive dist/ZCL-....tar.gz].
The optional --windows-exe path also checks the recorded baseline against the
Windows 1.6.0 executable. All requests stay on loopback. Inputs come from
tests/methods_reference.json, with one independent checkpoint per calculator.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import tempfile

from smoke import ROOT, check, serve, test_bundle


def compare(expected, actual, field):
    """Require exact user-visible responses. Allow roundoff in raw float metrics."""
    check(type(actual) is type(expected), f"{field}: different JSON types")
    if isinstance(expected, dict):
        check(expected.keys() == actual.keys(), f"{field}: fields differ")
        for key, value in expected.items():
            compare(value, actual[key], f"{field}.{key}")
    elif isinstance(expected, list):
        check(len(expected) == len(actual), f"{field}: lengths differ")
        for i, value in enumerate(expected):
            compare(value, actual[i], f"{field}[{i}]")
    elif isinstance(expected, float) and ".metrics." in field:
        check(math.isfinite(actual) and math.isclose(expected, actual, rel_tol=1e-11, abs_tol=1e-13),
              f"{field}: {expected!r} vs {actual!r}")
    else:
        check(expected == actual, f"{field}: {expected!r} vs {actual!r}")


def exercise(command, folder, env, cases, reference, label):
    with serve(command, folder, env) as (_, _, _, post):
        version = post("status", {})["version"]
        if label == "Windows executable":
            check(version == reference["version"], "Unexpected Windows release")
        results = {}
        for key, case in cases.items():
            result = post("methods/" + key, case["inputs"])
            table = result["table"]
            observed = float(table[case["row"]][table[0].index(case["field"])])
            check(observed == case["displayed"], f"{key}: displayed checkpoint differs")
            check(math.isclose(observed, case["expected"], rel_tol=5e-5, abs_tol=1e-12),
                  f"{key}: outside five-significant-figure accuracy")
            results[key] = result
        # Repeat the bound as a strict equivalence margin, then move one
        # decimal unit either side of it. The Windows interval anchors the test.
        from decimal import Decimal
        upper = Decimal(reference["results"]["agreement_limits"]["table"][1][2])
        for delta, decision in ((-1, "Not established"), (0, "Not established"), (1, "Yes")):
            margin = upper + delta * Decimal("1e-17")
            output = post("methods/agreement_limits", {"text": f"45,100,43,100,{margin}"})
            check(output["table"][1][-1] == decision, f"Boundary mismatch at {margin}")
    compare(reference["results"], results, label)
    cells = sum(len(row) for result in results.values() for row in result["table"])
    print(f"{label} {version}: {len(results)} Windows responses matched, "
          f"{cells} table cells including headers, {len(results)} numeric checkpoints.")
    return version, results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Linux distribution to unpack and test")
    parser.add_argument("--windows-exe", type=Path, help="Recheck the Windows release locally")
    args = parser.parse_args()
    baseline = Path(__file__).with_name("windows_reference.json")
    reference = json.loads(baseline.read_text(encoding="utf-8"))
    fixture = json.loads((ROOT / "tests/methods_reference.json").read_text(encoding="utf-8"))
    cases = fixture["methods"]
    check(fixture["synthetic"] is True and len(cases) == 40, "Expected 40 synthetic cases")
    check(cases.keys() == reference["results"].keys(), "Windows reference coverage differs")
    check(reference["version"] == "1.6.0", "Unexpected Windows reference")
    with tempfile.TemporaryDirectory(prefix="ZCL parity ") as tmp:
        folder = Path(tmp).resolve()
        env = dict(os.environ, XDG_DATA_HOME=str(folder / "user data"))
        env.pop("PYTHONPATH", None)
        env.pop("PYTHONHOME", None)
        if args.windows_exe:
            exe = args.windows_exe.resolve(strict=True)
            with exe.open("rb") as file:
                digest = hashlib.file_digest(file, "sha256").hexdigest()
            check(digest == reference["sha256"], "Different Windows executable")
            exercise([str(exe)], folder, env, cases, reference, "Windows executable")
        command = [sys.executable, "-B", str(ROOT / "app/main.py")]
        version, source = exercise(command, folder, env, cases, reference, "Shared source")
        if args.archive:
            command = test_bundle(args.archive.resolve(strict=True), folder, env)
            release, bundle = exercise(command, folder, env, cases, reference, "Linux archive")
            check(release == version, "Source and archive versions differ")
            compare(source, bundle, "source vs archive")
            print("Source and extracted distribution agree for all 40 Methods calculators.")


if __name__ == "__main__":
    main()
