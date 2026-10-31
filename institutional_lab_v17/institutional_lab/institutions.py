"""Minimal heritable allocator parameters; not an evolutionary fitness model."""
from dataclasses import dataclass, replace
from .kernel import Order, World, natural


@dataclass(frozen=True)
class InstitutionalGenome:
    """Parameters can be transmitted separately from a controller's identity.

    Quotas describe a joint two-site planner. This is not yet a constitutional
    decision procedure or faithful implementation of any named regime.
    Authority/succession/allocation/enforcement/exit_cost are descriptive only;
    quotas and governance labor are the only operational fields in this version.
    """
    authority: str = "joint planner"
    succession: str = "external selection"
    allocation: str = "quota"
    enforcement: int = 1
    exit_cost: int = 0
    a_quota: int = 10
    b_quota: int = 10
    governance_labor_per_site: int = 1

    def __post_init__(self):
        for name in ("authority", "succession", "allocation"):
            if not isinstance(getattr(self, name), str) or not getattr(self, name):
                raise ValueError(f"{name} must be a nonempty string")
        for name in ("enforcement", "exit_cost", "a_quota", "b_quota", "governance_labor_per_site"):
            natural(getattr(self, name), name)

    def orders(self):
        return [Order("A", "mine", self.a_quota), Order("B", "mine", self.b_quota),
                Order("A", "governance", self.governance_labor_per_site),
                Order("B", "governance", self.governance_labor_per_site)]

    def inherit(self, **mutations):
        """Explicit caller-supplied mutations, no fitness-driven selection implied."""
        return replace(self, **mutations)


@dataclass
class IndividualOutcomes:
    economic_return: int = 0
    # Unknown, not zero: the model does not simulate reproduction or ancestry.
    surviving_descendants: int | None = None
    dynastic_transitions: int = 0
    institutional_transmissions: int = 0


def succeed(world: World, site: str, successor: str, genome: InstitutionalGenome):
    """Transfer control while retaining ownership and physical inventories.

    Caller decides admissibility; this function does not enforce removal rights.
    """
    if site not in world.sites:
        raise ValueError("unknown site")
    world.change_control(site, world.ownership.get(site, "unassigned"), successor)
    return genome.inherit()
