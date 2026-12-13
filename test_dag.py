import pytest
from dag import topological_order


def test_simple_chain():
    wf = {"a": [], "b": ["a"], "c": ["b"]}
    assert topological_order(wf) == ["a", "b", "c"]


def test_diamond():
    wf = {"a": [], "b": ["a"], "c": ["a"], "d": ["b", "c"]}
    order = topological_order(wf)
    assert order[0] == "a" and order[-1] == "d"
    assert set(order) == {"a", "b", "c", "d"}


def test_cycle_raises():
    wf = {"a": ["b"], "b": ["a"]}
    with pytest.raises(ValueError):
        topological_order(wf)


def test_unknown_dependency_raises():
    wf = {"a": ["missing"]}
    with pytest.raises(ValueError):
        topological_order(wf)


def test_empty():
    assert topological_order({}) == []