import argparse
import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    rng = random.Random(42)
    day = date(2023, 1, 2)
    close = 100.0
    
    args.output.parent.mkdir(parents=True, exist_ok=True)

    with args.output.open("x", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["Date", "Open", "High", "Low", "Close", "Volume"])

        for bar in range(320):
            open_price = close * math.exp(rng.gauss(0, 0.003))

            drift = 0.003 * math.sin(bar / 12)
            close = open_price * math.exp(drift + rng.gauss(0, 0.012))
            high = max(open_price, close) * (1 + rng.uniform(0.001, 0.01))
            low = min(open_price, close) * (1 - rng.uniform(0.001, 0.01))

            writer.writerow(
                [
                    day.isoformat(),
                    f"{open_price:.4f}",
                    f"{high:.4f}",
                    f"{low:.4f}",
                    f"{close:.4f}",
                    rng.randint(100_000, 900_000),
                ]
            )

            day += timedelta(days=3 if day.weekday() == 4 else 1)


if __name__ == "__main__":
    main()
