"""Optional IBM Quantum backend (stub when no token)."""

from __future__ import annotations

import os
from typing import Any

from grover.runner import run_on_simulator


def ibm_token_configured() -> bool:
    token = os.environ.get("IBM_QUANTUM_TOKEN") or os.environ.get("QISKIT_IBM_TOKEN")
    return bool(token and token.strip())


def run_on_ibm(
    marked: str,
    backend_name: str | None = None,
    shots: int = 1024,
) -> dict[str, Any]:
    """
    Submit Grover job to IBM Quantum when a token is set.

    Without credentials, returns a stub result that delegates to the local simulator.
    """
    if not ibm_token_configured():
        sim = run_on_simulator(marked, shots=shots)
        return {
            "mode": "stub",
            "message": "IBM_QUANTUM_TOKEN not set; used local simulator",
            "marked": marked,
            "backend": sim.get("backend"),
            "shots": shots,
            "counts": sim.get("counts"),
            "top": sim.get("top"),
        }

    try:
        from qiskit_ibm_runtime import QiskitRuntimeService
    except ImportError as exc:
        return {
            "mode": "error",
            "message": "qiskit-ibm-runtime not installed",
            "error": str(exc),
        }

    from grover.circuit import build_grover_circuit

    service = QiskitRuntimeService(channel="ibm_quantum")
    backend = (
        service.backend(backend_name)
        if backend_name
        else service.least_busy(operational=True, simulator=False)
    )
    circuit = build_grover_circuit(marked)
    if isinstance(circuit, dict):
        return {
            "mode": "error",
            "message": "Qiskit required for IBM hardware execution",
        }

    job = backend.run(circuit, shots=shots)
    result = job.result()
    counts = result.get_counts()
    return {
        "mode": "ibm",
        "backend": backend.name,
        "shots": shots,
        "counts": counts,
        "top": max(counts, key=counts.get),
    }
