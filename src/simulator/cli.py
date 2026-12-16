import logging
import random
from datetime import date, timedelta
from pathlib import Path
from typing import Annotated

import typer

from simulator.generators.equipment import (
    generate_oven_logs_for_day,
    generate_plater_logs_for_day,
)
from simulator.generators.lims import generate_lims_samples_for_day
from simulator.generators.mes import generate_mes_events_for_day
from simulator.io import write_models_csv
from simulator.schemas import LimsBathSample, MesLotEvent, OvenProfileLog, PlaterCellLog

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

    bath_ah_per_l = 40.0  # Starting bath age; climbs ~40 AH/L per day
    totals = {"mes": 0, "plater": 0, "oven": 0, "lims": 0}

    for day_index in range(1, days + 1):
        sim_date = start_date + timedelta(days=day_index - 1)
        day_dir = output / f"date={sim_date.isoformat()}"

        mes_events = generate_mes_events_for_day(sim_date, day_index=day_index, rng=rng)
        plater_logs = generate_plater_logs_for_day(
            sim_date, mes_events, bath_ah_per_l=bath_ah_per_l, rng=rng
        )
        oven_logs = generate_oven_logs_for_day(sim_date, mes_events, rng=rng)
        lims_samples = generate_lims_samples_for_day(sim_date, bath_ah_per_l=bath_ah_per_l, rng=rng)

        write_models_csv(mes_events, MesLotEvent, day_dir / "mes_lot_history.csv")
        write_models_csv(plater_logs, PlaterCellLog, day_dir / "eq_plater_cells.csv")
        write_models_csv(oven_logs, OvenProfileLog, day_dir / "eq_oven_profiles.csv")
        write_models_csv(lims_samples, LimsBathSample, day_dir / "lims_bath_analysis.csv")

        totals["mes"] += len(mes_events)
        totals["plater"] += len(plater_logs)
        totals["oven"] += len(oven_logs)
        totals["lims"] += len(lims_samples)
        bath_ah_per_l += rng.uniform(35.0, 48.0)

    logger.info(
        "Simulation complete across %d days: mes=%d, plater=%d, oven=%d, lims=%d",
        days,
        totals["mes"],
        totals["plater"],
        totals["oven"],
        totals["lims"],
    )


if __name__ == "__main__":
    app()
