"""One resident's option to wait for a later offer under a live or expiring fallback."""
from fractions import Fraction


def compare_offer(*, p: Fraction, b: int, c: int, deadline: int,
                  early_tie: str, loss_b: int, loss_c: int, gain: int) -> dict:
    """Compare extraction to restraint using a fixed offer menu and draw.

    Values are incremental to staying. The incumbent chooses before the
    draw; under restraint the resident stays by assumption. All acceptance
    is binding. A zero-benefit route loses to staying.
    """
    for name, value in (("b", b), ("c", c), ("deadline", deadline),
                        ("loss_b", loss_b), ("loss_c", loss_c), ("gain", gain)):
        if type(value) is not int:
            raise TypeError(f"{name} must be an integer")
    if type(p) not in (int, Fraction):
        raise TypeError("p must be an exact rational")
    p = Fraction(p)
    if not 0 <= p <= 1 or min(b, c, gain) < 0:
        raise ValueError("invalid probability, utility or extraction gain")
    if deadline not in (0, 1) or early_tie not in ("accept", "wait"):
        raise ValueError("invalid deadline or early tie policy")

    # Highest item under terminal payoff; earlier item prevails in a tie.
    fallback = [("B", b)] if deadline == 1 else []
    terminal_stay = [("stay", 0)]
    success_route, success_value = max(
        terminal_stay + fallback + [("C", c)], key=lambda route: route[1])
    failure_route, failure_value = max(terminal_stay + fallback, key=lambda route: route[1])
    wait_value = p*success_value + (1-p)*failure_value
    if max(b, wait_value) == 0:
        action = "stay"
    elif wait_value == b:
        action = early_tie
    else:
        action = "wait" if wait_value > b else "accept"
    if action != "wait":
        success_route = failure_route = "B" if action == "accept" else "stay"

    loss = {"B": loss_b, "C": loss_c, "stay": 0}
    expected_loss = p*loss[success_route] + (1-p)*loss[failure_route]
    exit_probability = p*(success_route != "stay") + (1-p)*(failure_route != "stay")
    margin = gain - expected_loss
    return dict(p=str(p), b=b, c=c, deadline=deadline, early_tie=early_tie,
                loss_b=loss_b, loss_c=loss_c, gain=gain, accept_value=str(b),
                wait_value=str(wait_value), resident=action,
                branches={"success": success_route, "failure": failure_route},
                exit_probability=str(exit_probability), expected_loss=str(expected_loss),
                owner_margin=str(margin),
                owner="extract" if margin > 0 else "restrain" if margin < 0 else "tie")
