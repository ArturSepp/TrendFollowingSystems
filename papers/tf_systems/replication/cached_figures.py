"""Render the three cached process figures and two cached attribution figures."""

from enum import Enum
from papers.tf_systems.replication import mc_net_sharpe_paper_figs as process
from papers.tf_systems.replication import cross_system_attribution_figs as attribution


class Locals(Enum):
    CACHED_FIGURES = 1


def run_local(local: Locals) -> None:
    """Read frozen reference inputs; write reviewed candidates outside the checkout."""
    if local is not Locals.CACHED_FIGURES:
        raise ValueError(f'Unknown local case: {local}')
    process.run_local(local=process.Locals.PLOT)
    attribution.run_local(local=attribution.Locals.PLOT_FROM_CACHE)


if __name__ == '__main__':
    run_local(local=Locals.CACHED_FIGURES)
