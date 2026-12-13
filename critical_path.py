from dag import topological_order


def critical_path(workflow, durations):
    """Return (total_time, path) for the longest chain of tasks."""
    if not workflow:
        return 0, []

    order = topological_order(workflow)
    finish = {}      # earliest time each task can finish
    previous = {}    # which dependency made it start so late

    for task in order:
        start = 0
        previous[task] = None
        for dependency in workflow[task]:
            if finish[dependency] > start:
                start = finish[dependency]
                previous[task] = dependency
        finish[task] = start + durations[task]

    end_task = max(finish, key=finish.get)
    total = finish[end_task]

    path = []
    current = end_task
    while current is not None:
        path.append(current)
        current = previous[current]
    path.reverse()

    return total, path