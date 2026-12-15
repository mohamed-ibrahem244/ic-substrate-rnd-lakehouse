import logging
import random
from datetime import date, timedelta
from pathlib import Path
from typing import Annotated

import typer

from simulator.generators.mes import generate_mes_events_for_day, write_mes_csv

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("simulator")

app = typer.Typer(help="Synthetic R&D IC Substrate Fab Data Generator.")


@app.command()
def run(
    days: Annotated[int, typer.Option(min=1, max=365, help="Number of days to simulate.")] = 30,
    seed: Annotated[int, typer.Option(help="Random seed for reproducibility.")] = 42,
    output: Annotated[Path, typer.Option(help="Output directory for daily drops.")] = Path(
        "data/raw"
    ),
) -> None:
    """Generate synthetic daily R&D fab data drops."""
    output.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    start_date = date(2026, 12, 1)

    logger.info("Starting simulation: days=%d, seed=%d, output=%s", days, seed, output)

    total_mes_rows = 0
    for day_index in range(1, days + 1):
        sim_date = start_date + timedelta(days=day_index - 1)
        day_dir = output / f"date={sim_date.isoformat()}"

        mes_events = generate_mes_events_for_day(sim_date, day_index=day_index, rng=rng)
        write_mes_csv(mes_events, day_dir / "mes_lot_history.csv")
        total_mes_rows += len(mes_events)

    logger.info("Simulation complete. Wrote %d MES rows across %d days.", total_mes_rows, days)


if __name__ == "__main__":
    app()
