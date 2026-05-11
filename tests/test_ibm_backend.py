from grover.ibm_backend import ibm_token_configured, run_on_ibm


def test_stub_without_token(monkeypatch):
    monkeypatch.delenv("IBM_QUANTUM_TOKEN", raising=False)
    monkeypatch.delenv("QISKIT_IBM_TOKEN", raising=False)
    result = run_on_ibm("11", shots=128)
    assert result["mode"] == "stub"
    assert result["top"] in {"00", "01", "10", "11"}


def test_token_configured(monkeypatch):
    monkeypatch.setenv("IBM_QUANTUM_TOKEN", "fake-token")
    assert ibm_token_configured()
