import asyncio

from critpath import run_critpath
from fifo import run_fifo
from mock_model import MockModel
from workflow import Workflow


def build_workflows():
    batch_tasks = ["b" + str(i) for i in range(10)]
    workflows = [
        Workflow("batch", {t: [] for t in batch_tasks},
                 {t: 200 for t in batch_tasks}, deadline=6.0)
    ]
    for i in range(5):
        workflows.append(
            Workflow(
                "urgent" + str(i),
                {"a": [], "b": ["a"], "c": ["b"]},
                {"a": 100, "b": 100, "c": 100},
                deadline=0.8,
                arrival=0.05 + 0.1 * i,
            )
        )
    return workflows


def new_model():
    return MockModel(capacity=1_000_000, refill_per_sec=0, seed=1)


def main():
    slots = 2
    fifo = asyncio.run(run_fifo(build_workflows(), new_model(), slots))
    crit = asyncio.run(run_critpath(build_workflows(), new_model(), slots))

    print("workflow   FIFO latency  met   CritPath latency  met")
    for wf in build_workflows():
        f, c = fifo[wf.name], crit[wf.name]
        print(f"{wf.name:<10} {f['latency']:>11.2f}s  {str(f['met_deadline']):<5} "
              f"{c['latency']:>14.2f}s  {c['met_deadline']}")

    fifo_hits = sum(1 for k, v in fifo.items() if k != "_errors" and v["met_deadline"])
    crit_hits = sum(1 for k, v in crit.items() if k != "_errors" and v["met_deadline"])
    print()
    print("Deadlines met: FIFO", fifo_hits, "of 6 | CritPath", crit_hits, "of 6")


if __name__ == "__main__":
    main()