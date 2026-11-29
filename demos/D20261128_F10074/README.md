# Hysteresis vs fixed communication demo

This demo reproduces a narrow synthetic check of the claim:
A hysteresis-based switching rule keeps maximum estimation error lower than a fixed schedule with the same message budget in a 4-agent simulation.

Metric: Maximum absolute estimation error across all 4 agents and 2000 time steps; lower is safer.

Pass: True

Method:
- max_error 0.4516822150285853
- mean_error 0.08099762386843744
- comm_count 171

Baseline:
- max_error 2.9211872544292015
- mean_error 0.15467537571008666
- comm_count 480

Control:
- max_error 0.45952637472825875
- mean_error 0.081826861471694
- comm_count 80

The control uses the same local-trigger code with high=low, removing the stricter recovery bound while keeping the reconnect boundary.
