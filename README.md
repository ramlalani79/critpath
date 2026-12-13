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

## Results (10 trials)
| Scheduler | Urgent deadlines met | Urgent p50 | Urgent p95 | Batch avg latency |
|---|---|---|---|---|
| FIFO | [your number] | [..] | [..] | [..] |
| CritPath | [your number] | [..] | [..] | [..] |

## Limits
- The model is simulated, not a real API.
- Deadlines are 3x the ideal time; tighter deadlines are harder (see below).
- One process, no failures yet.

## Run
```
python -m pytest
python experiment.py
python make_chart.py
```