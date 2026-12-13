import asyncio
import json
import math
import random

from critpath import run_critpath
from fifo import run_fifo
from mock_model import MockModel
from workflow import Workflow

TRIALS = 10
SLOTS = 2


def percentile(values, p):
    """Nearest-rank percentile: p=95 means 95% of values are at or below it."""
    ordered = sorted(values)
    rank = math.ceil(p / 100 * len(ordered))
    return ordered[max(rank - 1, 0)]


def new_model(seed):
    return MockModel(capacity=1_000_000, refill_per_sec=0, seed=seed)


def random_workloads(seed):
    """One big batch job plus several urgent chains, different for each seed."""
    rng = random.Random(seed)
    model = new_model(seed)

    batch_names = ["b" + str(i) for i in range(rng.randint(6, 12))]
    workflows = [
        Workflow(
            "batch",
            {name: [] for name in batch_names},
            {name: rng.randint(150, 250) for name in batch_names},
            deadline=8.0,
        )
    ]

    for i in range(rng.randint(4, 6)):
        length = rng.randint(2, 4)
        names = ["s" + str(j) for j in range(length)]
        tasks = {names[0]: []}
        for j in range(1, length):
            tasks[names[j]] = [names[j - 1]]
        tokens = {name: rng.randint(80, 120) for name in names}
        ideal = sum(model.base_latency + t * model.per_token for t in tokens.values())
        workflows.append(
            Workflow(
                "urgent" + str(i),
                tasks,
                tokens,
                deadline=round(ideal * 3, 2),   # 3x the best possible time
                arrival=round(rng.uniform(0.0, 0.6), 2),
            )
        )
    return workflows


def summarize(name, all_results):
    urgent_latencies = []
    urgent_hits = 0
    batch_latencies = []
    for results in all_results:
        for workflow_name, info in results.items():
            if workflow_name == "_errors":
                continue
            if workflow_name == "batch":
                batch_latencies.append(info["latency"])
            else:
                urgent_latencies.append(info["latency"])
                if info["met_deadline"]:
                    urgent_hits += 1
    return {
        "scheduler": name,
        "urgent_workflows": len(urgent_latencies),
        "urgent_deadline_hit_rate": urgent_hits / len(urgent_latencies),
        "urgent_p50": percentile(urgent_latencies, 50),
        "urgent_p95": percentile(urgent_latencies, 95),
        "batch_avg_latency": sum(batch_latencies) / len(batch_latencies),
    }


def main():
    fifo_results = []
    crit_results = []
    for seed in range(TRIALS):
        print("trial", seed + 1, "of", TRIALS)
        fifo_results.append(
            asyncio.run(run_fifo(random_workloads(seed), new_model(seed), SLOTS))
        )
        crit_results.append(
            asyncio.run(run_critpath(random_workloads(seed), new_model(seed), SLOTS))
        )

    summary = [summarize("FIFO", fifo_results), summarize("CritPath", crit_results)]

    print()
    print("scheduler   urgent met   p50      p95      batch avg")
    for row in summary:
        print(
            f"{row['scheduler']:<11} {row['urgent_deadline_hit_rate'] * 100:>8.0f}%   "
            f"{row['urgent_p50']:>5.2f}s   {row['urgent_p95']:>5.2f}s   "
            f"{row['batch_avg_latency']:>5.2f}s"
        )

    with open("results.json", "w") as file:
        json.dump(summary, file, indent=2)
    print()
    print("Saved results.json")


if __name__ == "__main__":
    main()