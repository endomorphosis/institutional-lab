"""One-shot exit-claim sale with action-dependent verifiable evidence."""
from dataclasses import dataclass
from fractions import Fraction
import json


def _fraction(value):
    if type(value) not in (int, str, Fraction):
        raise ValueError("use an integer, rational string or Fraction")
    return Fraction(value)


@dataclass(frozen=True)
class Sale:
    high: Fraction
    low: Fraction
    gain: Fraction
    sold: Fraction
    reveal_restraint: Fraction
    reveal_extraction: Fraction

    def __post_init__(self):
        for k in self.__dataclass_fields__:
            object.__setattr__(self, k, _fraction(getattr(self, k)))
        if not 0 <= self.low < self.high or self.gain < 0 or not 0 < self.sold <= 1:
            raise ValueError("expected nonnegative dividend and gain, high > low and 0 < sold <= 1")
        if not 0 <= self.reveal_restraint < 1 or not 0 <= self.reveal_extraction < 1:
            raise ValueError("reveal rates must be in [0,1), so silence is always possible")

    def silent_quote(self, p):
        p = _fraction(p)
        if not 0 <= p <= 1:
            raise ValueError("extraction probability outside [0,1]")
        r = (1-p) * (1-self.reveal_restraint)
        e = p * (1-self.reveal_extraction)
        return (r*self.high + e*self.low) / (r+e)

    def _seller(self, dividend, reveal, quote):
        return (1-self.sold)*dividend + self.sold*(reveal*dividend + (1-reveal)*quote)

    def gap(self, quote):
        return (self.gain + self._seller(self.low, self.reveal_extraction, quote)
                - self._seller(self.high, self.reveal_restraint, quote))

    def buyer_profit(self, p):
        p = _fraction(p)
        quote = self.silent_quote(p)
        return self.sold * ((1-p)*(1-self.reveal_restraint)*(self.high-quote)
                            + p*(1-self.reveal_extraction)*(self.low-quote))

    def equilibria(self):
        """Return exact extraction probabilities, or None for the whole [0,1]."""
        g0, g1 = self.gap(self.high), self.gap(self.low)
        if g0 == g1 == 0:
            return None
        result = []
        if g0 <= 0:
            result.append(Fraction(0))
        if g0*g1 < 0:
            # Gap is affine in the silent price, not generally affine in p.
            theta = g1 / (g1-g0)  # posterior probability of restraint at the tie
            r = (1-theta) * (1-self.reveal_restraint)
            e = theta * (1-self.reveal_extraction)
            result.append(r/(r+e))
        if g1 >= 0:
            result.append(Fraction(1))
        return tuple(result)


def report():
    rates = [
        ("extraction_more_visible", "1/4", "3/4"),
        ("restraint_more_visible", "3/4", "1/4"),
        ("both_lower", "1/4", "1/4"),
        ("both_higher", "3/4", "3/4"),
        ("both_at_symmetric_threshold", "3/7", "3/7"),
    ]
    rows = {}
    for name, v_r, v_e in rates:
        sale = Sale(12, 5, 4, "3/4", v_r, v_e)
        eq = sale.equilibria()
        rows[name] = {
            "reveal_restraint": v_r, "reveal_extraction": v_e,
            "gap_at_restraint": str(sale.gap(sale.high)),
            "gap_at_extraction": str(sale.gap(sale.low)),
            "equilibria": "all probabilities in [0,1]" if eq is None else [
                {"extraction_probability": str(p), "silent_price": str(sale.silent_quote(p)),
                 "buyer_expected_profit": str(sale.buyer_profit(p))} for p in eq
            ],
        }
    return {"classification": "synthetic one-shot pricing game",
            "high": 12, "low": 5, "gain": 4, "sold": "3/4", "scenarios": rows}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
