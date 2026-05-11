from grover.circuit import build_grover_circuit, run_grover_statevector


def test_statevector_peaks_on_marked():
    probs = run_grover_statevector("11", 2, iterations=1)
    assert probs["11"] > probs["00"]
    assert probs["11"] > 0.9


def test_build_circuit_fallback_or_qiskit():
    circuit = build_grover_circuit("10", 2)
    if isinstance(circuit, dict):
        assert circuit["backend"] == "numpy-fallback"
        assert circuit["marked"] == "10"
    else:
        assert circuit.num_qubits == 2
