from slack import remaining_work


def can_meet_deadline(workflow, model):
    expected = {
        task: model.base_latency + workflow.tokens[task] * model.per_token
        for task in workflow.tasks
    }
    ideal = max(remaining_work(workflow.tasks, expected).values())
    return ideal <= workflow.deadline