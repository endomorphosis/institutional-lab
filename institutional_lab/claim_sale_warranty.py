"""Exact claim-sale replay with a pre-funded cash shortfall warranty."""
from dataclasses import dataclass
from fractions import Fraction
import json

from institutional_lab.asymmetric_sale_disclosure import Sale


@dataclass(frozen=True)
class WarrantedSale:
    sale: Sale
    funded_bond: Fraction

    def __post_init__(self):
        if type(self.funded_bond) not in (str, int, Fraction):
            raise ValueError("use an integer, rational string or Fraction")
        b = Fraction(self.funded_bond)
        if b < 0:
            raise ValueError("funded bond must be nonnegative")
        object.__setattr__(self, "funded_bond", b)

    @property
    def indemnity(self):
        d = self.sale.high - self.sale.low
        return min(self.funded_bond, self.sale.sold * d)

    def bundle(self, extract):
        s = self.sale
        return s.sold*s.low + self.indemnity if extract else s.sold*s.high

    def silent_prob_extraction(self, p):
        # The warranty changes cash upon revelation, not the evidence process.
        s = self.sale
        return (s.high-s.silent_quote(p))/(s.high-s.low)

    def silent_price(self, p):
        x = self.silent_prob_extraction(p)
        return (1-x)*self.bundle(False) + x*self.bundle(True)

    def seller_payoff(self, extract, price):
        s = self.sale
        dividend, reveal = ((s.low, s.reveal_extraction) if extract
                            else (s.high, s.reveal_restraint))
        direct = s.gain - self.indemnity if extract else 0
        # Remaining bond is returned. Sale proceeds price the whole bundle.
        return direct + (1-s.sold)*dividend + reveal*self.bundle(extract) + (1-reveal)*price

    def gap(self, price):
        return self.seller_payoff(True, price) - self.seller_payoff(False, price)

    def buyer_profit(self, p):
        if type(p) not in (str, int, Fraction):
            raise ValueError("use an integer, rational string or Fraction")
        p = Fraction(p)
        s = self.sale
        price = self.silent_price(p)
        return ((1-p)*(1-s.reveal_restraint)*(self.bundle(False)-price)
                + p*(1-s.reveal_extraction)*(self.bundle(True)-price))

    def equilibria(self):
        """Return exact extraction priors, or None for all priors."""
        g0 = self.gap(self.bundle(False))
        g1 = self.gap(self.bundle(True))
        if g0 == g1 == 0:
            return None
        found = [Fraction(0)] if g0 <= 0 else []
        if g0*g1 < 0:
            x = g0/(g0-g1)  # posterior weight of extraction at the unique tie
            r = x*(1-self.sale.reveal_restraint)
            e = (1-x)*(1-self.sale.reveal_extraction)
            found.append(r/(r+e))
        if g1 >= 0:
            found.append(Fraction(1))
        return tuple(found)


def report():
    def one(vr, ve, bonds):
        sale = Sale(12, 5, 4, "3/4", vr, ve)
        rows = []
        for b in bonds:
            cash = WarrantedSale(sale, b)
            eq = cash.equilibria()
            rows.append({
                "bond": str(b), "indemnity": str(cash.indemnity),
                "gap_at_restraint": str(cash.gap(cash.bundle(False))),
                "gap_at_extraction": str(cash.gap(cash.bundle(True))),
                "equilibria": "all probabilities in [0,1]" if eq is None else [
                    {"extraction_probability": str(p), "silent_bundle_price": str(cash.silent_price(p)),
                     "buyer_expected_profit": str(cash.buyer_profit(p))} for p in eq
                ],
            })
        return {"reveal_restraint": str(vr), "reveal_extraction": str(ve), "bond_cases": rows}

    return {
        "classification": "synthetic one-shot comparison with funded warranty",
        "high": 12, "low": 5, "gain": 4, "sold": "3/4",
        "opaque": one(0, 0, [0, 1, "9/4", 3, "21/4", 6]),
        "extraction_more_visible": one("1/4", "3/4", [0, "5/4", "3/2"]),
        "restraint_more_visible": one("3/4", "1/4", [0, "5/4", "3/2"]),
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
