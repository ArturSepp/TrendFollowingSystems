# Paper inputs

*Author: [Artur Sepp](https://github.com/ArturSepp)*

Project: [TrendFollowingSystems](https://github.com/ArturSepp/TrendFollowingSystems).
Software citation: [CITATION.cff](https://github.com/ArturSepp/TrendFollowingSystems/blob/main/CITATION.cff).

Set `TF_RESOURCE_PATH` to a folder of licensed historical inputs outside the checkout.
`trendfollowing.universe.load_data()` reads those files for empirical replication.
Keep the data out of this workspace.

[reference/](reference/README.md) contains the nine preserved Monte Carlo/grid
caches needed for available cached exhibits, with a SHA-256 inventory. New run
results belong in the external runtime. Restricted inputs, if needed, go into
ignored `local/` and must not be substituted silently for frozen inputs.
