"""Fixed-capacity fallback hold and reoffer model, independent of engine defaults."""
from fractions import Fraction


def compare(*, p: Fraction, deadline: int, lag: int, tie: str, loss_y: int) -> dict:
    """Compare two offer protocols, holding X's information and Y's clock fixed.

    X can use B or C, Y can only use B. B has one place. A temporary hold
    is not a departure. No one moves under restraint in this fixture.
    """
    if type(p) not in (int, Fraction):
        raise TypeError("p must be an exact rational")
    p = Fraction(p)
    if type(deadline) is not int or type(lag) is not int or type(loss_y) is not int:
        raise TypeError("deadline, lag and Y loss must be integers")
    if not 0 <= p <= 1 or deadline < 0 or lag < 0 or tie not in ("accept", "wait"):
        raise ValueError("invalid probability, clock or tie rule")

    def realized(choice, success):
        if choice == "accept":
            x, release = "B", None
        elif choice == "wait":
            x, release = ("C" if success else "stay"), 0
        else:  # hold B, then replace it if the better C offer arrives
            x, release = ("C" if success else "B"), (1 if success else None)
        reoffer = None if release is None else release + lag
        y = "B" if reoffer is not None and reoffer <= deadline else "stay"
        return dict(x=x, y=y, release=release, reoffer=reoffer, b_vacant=x != "B" and y != "B")

    def evaluate(choice):
        success, failure = realized(choice, True), realized(choice, False)

        def expect(fn):
            return p*fn(success)+(1-p)*fn(failure)

        x_exit = expect(lambda row: row["x"] != "stay")
        y_exit = expect(lambda row: row["y"] == "B")
        loss_x = {"B": 4, "C": 8, "stay": 0}
        loss = expect(lambda row: loss_x[row["x"]] + loss_y*(row["y"] == "B"))
        margin = Fraction(27, 4)-loss
        return dict(choice=choice, success=success, failure=failure, x_exit=str(x_exit),
                    y_exit=str(y_exit), total_exit=str(x_exit+y_exit), loss=str(loss),
                    margin=str(margin),
                    owner="extract" if margin > 0 else "restrain" if margin < 0 else "tie")

    # The short arm's immediate fallback has value 4. In the hold arm
    # waiting without a fallback ties holding only with certain C arrival.
    short_policy = "wait" if 10*p > 4 or (10*p == 4 and tie == "wait") else "accept"
    hold_policy = "wait" if p == 1 and tie == "wait" else "hold"
    return dict(p=str(p), deadline=deadline, lag=lag, tie=tie, loss_y=loss_y,
                short=evaluate(short_policy), hold=evaluate(hold_policy))
