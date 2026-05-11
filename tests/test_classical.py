from grover.classical import brute_force_marked_bitstring, brute_force_search


def test_brute_force_search():
    items = ["a", "b", "c"]
    idx, val, q = brute_force_search(items, lambda x: x == "b")
    assert idx == 1
    assert val == "b"
    assert q == 2


def test_brute_force_marked_bitstring():
    idx, found, queries = brute_force_marked_bitstring(2, "11")
    assert found == "11"
    assert idx == 3
    assert queries == 4
