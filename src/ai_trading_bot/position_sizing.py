import math
from fractions import Fraction

def max_affordable_shares(price: float, cash_limit: float) -> int:
    if not math.isfinite(price) or price <= 0:
        raise ValueError("Share price must be finite and positive")
    
    if not math.isfinite(cash_limit) or cash_limit < 0:
        raise ValueError("Cash limit must be finite and non-negative")

    return Fraction(str(cash_limit)) // Fraction(str(price))
