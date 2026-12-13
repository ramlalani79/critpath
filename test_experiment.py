from experiment import percentile, random_workloads


def test_percentile_basic():
    assert percentile([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 95) == 10
    assert percentile([1, 2, 3, 4], 50) == 2
    assert percentile([5], 95) == 5


def test_same_seed_gives_same_workloads():
    assert random_workloads(3) == random_workloads(3)


def test_different_seeds_differ():
    assert random_workloads(1) != random_workloads(2)


def test_each_trial_has_a_batch_and_urgent_work():
    workflows = random_workloads(0)
    assert workflows[0].name == "batch"
    assert len(workflows) >= 5