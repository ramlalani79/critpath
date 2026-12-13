from collections import deque


def topological_order(workflow):
    # 1. Every dependency must be a real task
    for task in workflow:
        for dependency in workflow[task]:
            if dependency not in workflow:
                raise ValueError("Unknown dependency: " + dependency)

    # 2. How many dependencies does each task have?
    counts = {}
    for task in workflow:
        counts[task] = len(workflow[task])

    # 3. Who is waiting for each task?
    waiting_on = {}
    for task in workflow:
        waiting_on[task] = []
    for task in workflow:
        for dependency in workflow[task]:
            waiting_on[dependency].append(task)

    # 4. Start with tasks that need nothing
    queue = deque()
    for task in workflow:
        if counts[task] == 0:
            queue.append(task)

    # 5. Take a task, then free the tasks waiting for it
    result = []
    while queue:
        current = queue.popleft()
        result.append(current)
        for next_task in waiting_on[current]:
            counts[next_task] -= 1
            if counts[next_task] == 0:
                queue.append(next_task)

    # 6. If some tasks never ran, there is a cycle
    if len(result) != len(workflow):
        raise ValueError("Cycle detected")

    return result