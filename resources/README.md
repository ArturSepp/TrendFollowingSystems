# Repository resources

*Author: [Artur Sepp](https://github.com/ArturSepp) / First recorded: [2026-07-22](https://github.com/ArturSepp/TrendFollowingSystems/commit/b363d29d10ab64b3c10b9fe27108937655063029)*

Implemented in [trendfollowing](https://github.com/ArturSepp/TrendFollowingSystems).
Software citation: [CITATION.cff](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/CITATION.cff).

This directory retains ignored legacy local research caches. New paper runs
must use the configured external runtime rather than write into this checkout.
The nine tracked tf_systems reference caches now live in
`papers/tf_systems/replication/data/reference/`. Both paper workspaces and this
root resources directory are excluded from Python distributions.

Historical market data are external from 2.0.0. Set `TF_RESOURCE_PATH` to a folder
of licensed CSVs for `trendfollowing.universe.load_data()`. The
[data guide](../docs/futures_universe_and_costs.md) describes the schema.
The public examples use `trendfollowing.universe.generate_synthetic_data()`.
