# Conserved migration and portable resource allocations

`migrate_and_step` performs one complete physical/demographic tick and an
end-of-tick migration batch. Do not also call `CoupledWorld.step` for that same
intended tick. Empty migration batches are allowed.

The caller proposes `Migration(person, destination, food, material, food_cost,
labor_cost)` records. Food/material are existing quantities allocated from the
origin site's pool; this is not personal-title enforcement. Default travel cost
is one food and one origin-site labor unit, both configurable explicit assumptions.

All outgoing quantities are reserved from a common initial snapshot. Reserved
portable assets enter counted `World.transit_food` and `transit_material` escrow;
they cannot be used by production, consumption or another outgoing request.
Travel food is recorded in biological outflows. Migration labor is reserved in
the same kernel budget as care, governance and production. New harvest, mining
and incoming transfers cannot finance this tick's outgoing transfers.

Individuals consume food and care at their origin this tick, then surviving
migrants and their carried allocations arrive. Newborns stay at their gestator's
pre-move site: family migration is not implicitly authorized. Transit is instant
at the modeled tick boundary and has no spoilage. No roads, transport capacity,
travel hazards, legal rights, borders, housing or market transaction is modeled.

Optional `admission` maps explicitly allow destinations; unspecified sites in an
explicit map are denied. `None` allows all destinations. Optional `capacity`
limits final living headcount, including simultaneous departures and newborns.
It is an admission-policy constraint, **not physical housing capacity**. No map
means no capacity constraint. A migrant's death during the proposed tick makes
the whole proposal infeasible, with no committed aging or costs; experiment
controllers must handle such rejections and not silently drop them.

Everything commits together or rolls back, including physical stocks, accounting,
residence, population and random state. Successful calls leave both transit fields
zero. Generic `World` accepts counted initial transit for diagnostics, but the
public migration wrapper rejects outstanding transit to avoid mixing transactions.

`voluntary_destination(stay_value, offers)` selects only strict net utility gains,
with lexical destination tie-breaking. Supplied utilities are model inputs, not
measured welfare; this decision helper does not itself move or debit anything.
Utility-denominated moving cost is distinct from physical food/labor requirements.
