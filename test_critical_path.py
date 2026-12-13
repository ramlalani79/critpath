from critical_path import critical_path


def test_chain():
    wf = {"a": [], "b": ["a"], "c": ["b"]}
    durations = {"a": 1, "b": 2, "c": 3}
    assert critical_path(wf, durations) == (6, ["a", "b", "c"])


def test_diamond():
    wf = {"a": [], "b": ["a"], "c": ["a"], "d": ["b", "c"]}
    durations = {"a": 2, "b": 3, "c": 1, "d": 2}
    assert critical_path(wf, durations) == (7, ["a", "b", "d"])


def test_single_task():
    assert critical_path({"a": []}, {"a": 5}) == (5, ["a"])


def test_empty():
    assert critical_path({}, {}) == (0, [])