from dag import topological_order


def remaining_work(workflow, durations):
    """For each task: how long it still takes from its start to the very end
    of the workflow, following the longest chain (the critical path)."""
    order = topological_order(workflow)

    successors = {task: [] for task in workflow}
    for task in workflow:
        for dependency in workflow[task]:
            successors[dependency].append(task)

    remaining = {}
    for task in reversed(order):
        longest_after = 0
        for next_task in successors[task]:
            if remaining[next_task] > longest_after:
                longest_after = remaining[next_task]
        remaining[task] = durations[task] + longest_after
    return remaining