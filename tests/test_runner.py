from grover.runner import run_on_simulator


def test_simulator_runs_without_credentials():
    result = run_on_simulator("11", shots=512, seed=1)
    assert result["shots"] == 512
    assert "counts" in result
    assert result["top"] in {"00", "01", "10", "11"}
    assert result["counts"][result["top"]] > 0
