"""Simulator runner: Qiskit Aer when available, otherwise numpy statevector."""

from __future__ import annotations

from typing import Any

from grover.circuit import (
    _HAS_QISKIT,
    build_grover_circuit,
    run_grover_statevector,
)

_HAS_AER = False
if _HAS_QISKIT:
    try:
        from qiskit_aer import AerSimulator

        _HAS_AER = True
    except ImportError:
        AerSimulator = None  # type: ignore[misc, assignment]


def run_on_simulator(
    marked: str,
    shots: int = 1024,
    seed: int | None = 42,
) -> dict[str, Any]:
    """
    Execute Grover on a simulator and return measurement statistics.

    Works without IBM credentials. Uses Aer if installed, else statevector sampling.
    """
    n = len(marked)
    circuit = build_grover_circuit(marked, n)

    if _HAS_AER and _HAS_QISKIT and not isinstance(circuit, dict):
        return _run_aer(circuit, shots, seed)

    probs = (
        circuit["probabilities"]
        if isinstance(circuit, dict)
        else run_grover_statevector(marked, n)
    )
    return _sample_from_probs(probs, shots, seed)


def _run_aer(circuit: Any, shots: int, seed: int | None) -> dict[str, Any]:
    sim = AerSimulator()
    job = sim.run(circuit, shots=shots, seed_simulator=seed)
    result = job.result()
    counts = result.get_counts()
    return {
        "backend": "aer",
        "shots": shots,
        "counts": counts,
        "top": max(counts, key=counts.get),
    }


def _sample_from_probs(
    probs: dict[str, float],
    shots: int,
    seed: int | None,
) -> dict[str, Any]:
    import numpy as np

    labels = list(probs.keys())
    p = np.array([probs[k] for k in labels], dtype=float)
    p /= p.sum()
    rng = np.random.default_rng(seed)
    indices = rng.choice(len(labels), size=shots, p=p)
    counts: dict[str, int] = {k: 0 for k in labels}
    for i in indices:
        counts[labels[i]] += 1
    top = max(counts, key=counts.get)
    return {
        "backend": "statevector-sample",
        "shots": shots,
        "counts": counts,
        "top": top,
    }
