# 5G slice periodic coordination demo

Run `python run.py --seed N --out results.json`.

Claim: Periodic global coordination reduces average SLA violations compared with independent equal-share slice agents in a seeded synthetic 5G slice allocation sweep.
Level: L1
Metric: SLA violation rate: fraction of slice-step decisions where allocation < current_demand.

The simulation uses nine synthetic demand scenarios. The baseline allocates an equal share independently per slice-step. The method updates global targets every update interval from recent demand histories, using mean plus a fraction of standard deviation, and normalizes targets to total capacity. The control applies the same code path after reversing row order, which removes the correct global mapping while preserving redistribution.

Baseline SLA violation rate: 0.3544583333333333
Method SLA violation rate: 0.17277777777777778
Control SLA violation rate: 0.3922777777777778
Pass: True
Seeds in this run: [1, 101]

Pass rule: method rate at most eighty-five percent of baseline rate, method wins at least seven scenarios, baseline rate inside the bounded range specified by the plan, and control rate at least ninety percent of baseline rate.
