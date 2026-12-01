"""Separate copper-recycling accounting frames and a synthetic resource witness."""

from fractions import Fraction as F
import json
from pathlib import Path

from institutional_lab import circular_resources as kernel

SOURCE = Path(__file__).with_name("source_rows.json")
HISTORIC_FIELDS = tuple("""
    old_generated old_recovered_from_domestic_generation old_unrecovered_balancing_item
    old_scrap_imports old_scrap_stock_draw old_theoretical_supply_reported
    old_actual_supply_reported old_scrap_exports old_at_domestic_copper_producers
    old_at_domestic_noncopper_producers old_consumed_inventory_adjusted
    new_scrap_generated_and_consumed
""".split())
MODERN_FIELDS = tuple("""
    postconsumer_output_estimate manufacturing_scrap_output_estimate
    primary_refined_output_estimate refined_imports_estimate refined_exports_estimate
    refined_stock_end_current_year_estimate refined_stock_end_previous_year
    apparent_consumption_reported_estimate
""".split())


def nonnegative_integer_rows(rows, fields):
    if any(type(rows[k]) is not int or rows[k] < 0 for k in fields):
        raise ValueError("flow quantities must be nonnegative integer source rows")


def historic_accounts(h):
    nonnegative_integer_rows(h, HISTORIC_FIELDS)
    generated = h["old_generated"]
    recovered = h["old_recovered_from_domestic_generation"]
    imports, draw = h["old_scrap_imports"], h["old_scrap_stock_draw"]
    exports = h["old_scrap_exports"]
    actual = h["old_actual_supply_reported"]
    sector_sum = h["old_at_domestic_copper_producers"] + h["old_at_domestic_noncopper_producers"]
    consumed = h["old_consumed_inventory_adjusted"]
    theory = generated + imports + draw
    if not (0 < generated and recovered <= generated and 0 < actual and exports <= actual
            and consumed + exports <= theory):
        raise ValueError("invalid 2004 source denominators or bounded ratios")
    return dict(
        domestic_generation_recovered_share=F(recovered, generated),
        usgs_old_scrap_efficiency=F(consumed + exports, theory),
        exported_share_of_actual_old_scrap_supply=F(exports, actual),
        figure_domestic_sector_sum=sector_sum,
        equation_consumed_minus_figure_sector_sum=consumed - sector_sum,
        residuals=dict(
            generated_minus_recovered_and_unrecovered=generated-recovered-h["old_unrecovered_balancing_item"],
            reported_theoretical_minus_component_sum=h["old_theoretical_supply_reported"]-theory,
            reported_actual_minus_recovered_imports_and_draw=actual-recovered-imports-draw,
            reported_actual_minus_export_and_domestic_sector_sum=actual-exports-sector_sum,
        ),
    )


def modern_accounts(m):
    nonnegative_integer_rows(m, MODERN_FIELDS)
    old, new = m["postconsumer_output_estimate"], m["manufacturing_scrap_output_estimate"]
    scrap = old + new
    refined_net_trade = m["refined_imports_estimate"] - m["refined_exports_estimate"]
    stock_draw = m["refined_stock_end_previous_year"] - m["refined_stock_end_current_year_estimate"]
    apparent = m["primary_refined_output_estimate"] + old + refined_net_trade + stock_draw
    supply = apparent + new
    if not 0 < scrap <= supply:
        raise ValueError("invalid 2025 reconstructed supply or scrap output")
    return dict(
        scrap_derived_output=scrap,
        manufacturing_share_of_scrap_derived_output=F(new, scrap),
        refined_stock_draw_signed=stock_draw,
        supply_reconstructed_from_printed_components=supply,
        scrap_share_of_reconstructed_supply=F(scrap, supply),
        apparent_reconstructed_from_printed_components=apparent,
        apparent_reported_minus_reconstructed=m["apparent_consumption_reported_estimate"]-apparent,
    )


def kernel_receipt(collection, processing):
    """One retired item, then all collected scrap processed next tick."""
    recipes = dict(kernel.ResourceTechnology().recipes)
    recipes["recycle"] = kernel.Recipe(capacity=100)
    tech = kernel.ResourceTechnology(
        collection_yield=collection, recycle_yield=processing, equipment_mass=100,
        delivered_energy=100, recipes=recipes,
    )
    state = kernel.ResourceState(equipment=[kernel.Equipment(0, mass=100, expires=1)])
    kernel.begin_tick(state, tech, 1)
    retire = kernel.commit_plan(state, kernel.ResourcePlan((kernel.ResourceOrder("retire", equipment_id=0),)),
                                tech, available_labor=100, funded_food=0)
    if not retire.accepted:
        raise RuntimeError(retire.reason)
    kernel.end_tick(state, tech)
    collected, missed = state.scrap, state.inaccessible
    kernel.begin_tick(state, tech, 2)
    recycle = kernel.commit_plan(state, kernel.ResourcePlan((kernel.ResourceOrder("recycle", collected),)),
                                 tech, available_labor=100, funded_food=0)
    if not recycle.accepted:
        raise RuntimeError(recycle.reason)
    kernel.end_tick(state, tech)
    state.check()
    return dict(retired=state.initial_mass, collected=collected, not_collected=missed,
                processed=collected-state.scrap, returned_refined=state.refined,
                processing_loss=state.inaccessible-missed,
                energy_used=state.cumulative_used, labor_used=retire.labor+recycle.labor)


def report(source):
    if (source["unit"] != "thousand metric tons of contained copper" or source["geography"] != "United States"
            or source["historic"]["year"] != 2004 or source["modern"]["year"] != 2025):
        raise ValueError("wrong geography, source years or material unit")
    return dict(
        schema="institutional-lab/copper-recycling-accounting/v1",
        empirical=dict(historic=historic_accounts(source["historic"]), modern=modern_accounts(source["modern"])),
        synthetic_kernel=dict(
            scope="Two exact transactions per fixture, arbitrary model units; not fitted to USGS.",
            low_collection=kernel_receipt(F(2, 5), F(1)),
            low_processing=kernel_receipt(F(4, 5), F(1, 2)),
        ),
    )


if __name__ == "__main__":
    source = json.loads(SOURCE.read_bytes())
    print(json.dumps(report(source), default=str, sort_keys=True, indent=2))
