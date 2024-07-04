"""Classical brute-force search baseline for Grover-style problems."""

from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def brute_force_search(
    items: list[T],
    predicate: Callable[[T], bool],
) -> tuple[int | None, T | None, int]:
    """
    Scan *items* until *predicate* is true.

    Returns (index, item, queries) where queries is the number of checks performed.
    """
    for i, item in enumerate(items):
        if predicate(item):
            return i, item, i + 1
    return None, None, len(items)


def brute_force_marked_bitstring(
    num_qubits: int,
    marked: str,
) -> tuple[int, str, int]:
    """
    Search all n-bit strings for *marked* (MSB-left notation, e.g. ``"11"``).

    Returns (index, bitstring, queries).
    """
    if len(marked) != num_qubits or any(c not in "01" for c in marked):
        raise ValueError(f"marked must be a {num_qubits}-bit string")

    space = [format(i, f"0{num_qubits}b") for i in range(2**num_qubits)]

    def is_marked(s: str) -> bool:
        return s == marked

    idx, found, queries = brute_force_search(space, is_marked)
    if found is None:
        raise RuntimeError("marked state not in search space")
    return idx, found, queries
