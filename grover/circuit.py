"""Grover circuit builder (Qiskit when available, numpy statevector fallback)."""

from __future__ import annotations

import math
from typing import Any

import numpy as np

_HAS_QISKIT = False
try:
    from qiskit import QuantumCircuit
    from qiskit.circuit.library import GroverOperator, PhaseOracle

    _HAS_QISKIT = True
except ImportError:
    QuantumCircuit = None  # type: ignore[misc, assignment]


def _marked_index_lsb(marked: str) -> int:
    """Basis index with qubit 0 as LSB (Qiskit bit ordering)."""
    if any(c not in "01" for c in marked):
        raise ValueError("marked must be a bit string")
    return int(marked[::-1], 2)


def _numpy_diffusion(num_qubits: int) -> np.ndarray:
    dim = 2**num_qubits
    s = np.ones(dim, dtype=np.complex128) / math.sqrt(dim)
    return 2.0 * np.outer(s, s.conj()) - np.eye(dim, dtype=np.complex128)


def _numpy_oracle(num_qubits: int, marked: str) -> np.ndarray:
    dim = 2**num_qubits
    oracle = np.eye(dim, dtype=np.complex128)
    oracle[_marked_index_lsb(marked), _marked_index_lsb(marked)] = -1.0
    return oracle


def run_grover_statevector(
    marked: str,
    num_qubits: int | None = None,
    iterations: int | None = None,
) -> dict[str, float]:
    """
    Run Grover via statevector simulation (no Qiskit required).

    Returns basis-state probabilities keyed by MSB-left bitstrings.
    """
    n = num_qubits if num_qubits is not None else len(marked)
    if len(marked) != n:
        raise ValueError("marked length must match num_qubits")

    iters = iterations if iterations is not None else max(1, int(round(math.pi / 4 * math.sqrt(2**n))))
    dim = 2**n
    psi = np.ones(dim, dtype=np.complex128) / math.sqrt(dim)

    oracle = _numpy_oracle(n, marked)
    diffusion = _numpy_diffusion(n)

    for _ in range(iters):
        psi = diffusion @ oracle @ psi

    probs = np.abs(psi) ** 2
    return {format(i, f"0{n}b"): float(probs[i]) for i in range(dim)}


def build_grover_circuit(marked: str, num_qubits: int | None = None) -> Any:
    """
    Build a Grover circuit.

    Uses Qiskit when installed; otherwise returns a lightweight dict description.
    """
    n = num_qubits if num_qubits is not None else len(marked)
    if len(marked) != n:
        raise ValueError("marked length must match num_qubits")

    if _HAS_QISKIT:
        return _build_qiskit_circuit(marked, n)

    iters = max(1, int(round(math.pi / 4 * math.sqrt(2**n))))
    return {
        "backend": "numpy-fallback",
        "num_qubits": n,
        "marked": marked,
        "iterations": iters,
        "probabilities": run_grover_statevector(marked, n, iters),
    }


def _build_qiskit_circuit(marked: str, num_qubits: int) -> "QuantumCircuit":
    """Construct Qiskit Grover circuit for a single marked basis state."""
    idx = _marked_index_lsb(marked)
    oracle_expr = f"{{'{idx}': 1}}"
    oracle = PhaseOracle(oracle_expr)
    grover_op = GroverOperator(oracle)
    qc = QuantumCircuit(num_qubits, num_qubits)
    qc.compose(grover_op, inplace=True)
    qc.measure_all()
    return qc


def qiskit_available() -> bool:
    return _HAS_QISKIT
