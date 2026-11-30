"""Exact constructed housing-deposit close and refund schedules."""
import json

from institutional_lab.deposit_rollover_exit import evaluate


def build():
    base = dict(opening_cash=250, old_deposit=700, old_deduction=100, new_deposit=700,
                moving_cost=50, rollover_limit=600, release_delay=2,
                offer_first=0, offer_last=0, daily_net=[0, 0, 0, 600])
    cases = {
        "offer_expires_before_cash": dict(offer_last=1),
        "both_funded_same_terminal_cash": dict(opening_cash=800, daily_net=[0, 0, 0]),
        "rollover_close_then_shortfall": dict(daily_net=[0, -110, 0, 600]),
        "same_terminal_cash_hides_shortfall": dict(opening_cash=800, daily_net=[0, -100, 0]),
        "partial_transfer_holds_residual": dict(rollover_limit=500, release_delay=5,
                                               daily_net=[0, 0, 0]),
    }
    return dict(schema="institutional-lab/deposit-rollover-exit-examples/v1",
                role="synthetic transfer timing; no calibrated housing or mobility rates",
                panels={k: evaluate(**(base | overrides)) for k, overrides in cases.items()})


if __name__ == "__main__":
    print(json.dumps(build(), indent=2, sort_keys=True))
