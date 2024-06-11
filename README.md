# grover-ibm-quantum

Grover search demo with a classical brute-force baseline, a Qiskit circuit builder (numpy fallback when Qiskit is not installed), Aer/local simulator execution, and an optional IBM Quantum backend stub.

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -e ".[dev]"
pytest
python scripts/benchmark.py
```

Optional Qiskit stack:

```bash
pip install -e ".[qiskit,dev]"
```

## Layout

| Path | Role |
|------|------|
| `grover/classical.py` | Brute-force search baseline |
| `grover/circuit.py` | Qiskit Grover circuit or numpy statevector |
| `grover/runner.py` | Aer simulator or sampled statevector |
| `grover/ibm_backend.py` | IBM runtime when token set; simulator stub otherwise |
| `scripts/benchmark.py` | Writes `results/benchmark.json` |

## IBM credentials

Set `IBM_QUANTUM_TOKEN` (or `QISKIT_IBM_TOKEN`) and install `qiskit-ibm-runtime` to run on hardware. **Tests pass without any token** using simulator/stub mode.

## Hardware vs classical

For 2 qubits, classical search needs up to 4 oracle calls; Grover needs O(√N) iterations. Run `scripts/benchmark.py` to compare timings and success probability locally.
