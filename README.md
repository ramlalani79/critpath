# CritPath

A deadline-aware scheduler for AI agent workflows that share one model quota.

## Problem
Many workflows share one rate-limited model. First-come-first-served makes
urgent workflows wait behind big batch jobs, so they miss their deadlines.

## Hypothesis
Ordering model calls by latest start time (arrival + deadline - remaining
critical-path time) lets more urgent workflows meet their deadlines than FIFO,
at the cost of slower batch jobs.

## Method
- Fake model with latency and a token quota (`mock_model.py`), fixed random seeds.
- 10 random workloads: 1 batch job + 4-6 urgent chains, 2 model slots.
- Baseline: FIFO (`fifo.py`). Candidate: CritPath (`critpath.py`).
- Run `python experiment.py` to reproduce.

## Results (10 trials, 50 urgent workflows)
| Scheduler | Urgent deadlines met | Urgent p50 | Urgent p95 | Batch avg latency |
|---|---|---|---|---|
| FIFO | 26% (13 of 50) | 1.08s | 1.65s | 0.77s |
| CritPath | 98% (49 of 50) | 0.49s | 1.04s | 1.50s |

CritPath met far more urgent deadlines and cut urgent p95 latency by about 37%,
but batch jobs finished about twice as slowly. Timings vary a little between
runs on the same laptop.

![Results chart](results.png)

## Limits
- The model is simulated, not a real API.
- Deadlines are 3x the ideal time. With much tighter deadlines (1.5x), CritPath
  also misses many, because a scheduler cannot create capacity that is not there.
  Planned fix: admission control, which rejects impossible workflows early.
- One process, no failures yet.

## Run
```
python -m pytest
python experiment.py
python make_chart.py
```