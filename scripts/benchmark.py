#!/usr/bin/env python3
"""Benchmark classical vs simulator Grover for 2-qubit demo."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from grover.classical import brute_force_marked_bitstring  # noqa: E402
from grover.circuit import run_grover_statevector  # noqa: E402
from grover.runner import run_on_simulator  # noqa: E402


def main() -> None:
    marked = "11"
    n = 2

    t0 = time.perf_counter()
    idx, found, queries = brute_force_marked_bitstring(n, marked)
    classical_ms = (time.perf_counter() - t0) * 1000

    t1 = time.perf_counter()
    probs = run_grover_statevector(marked, n)
    statevector_ms = (time.perf_counter() - t1) * 1000

    t2 = time.perf_counter()
    sim = run_on_simulator(marked, shots=2048, seed=0)
    sim_ms = (time.perf_counter() - t2) * 1000

    payload = {
        "marked": marked,
        "num_qubits": n,
        "classical": {
            "index": idx,
            "found": found,
            "queries": queries,
            "elapsed_ms": round(classical_ms, 4),
        },
        "quantum_statevector": {
            "success_probability": probs[marked],
            "elapsed_ms": round(statevector_ms, 4),
        },
        "simulator": {
            "backend": sim["backend"],
            "top_measurement": sim["top"],
            "shots": sim["shots"],
            "elapsed_ms": round(sim_ms, 4),
        },
    }

    out = ROOT / "results" / "benchmark.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
