import logging
from pathlib import Path
from typing import Annotated

import typer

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
    logger.info("Starting simulation: days=%d, seed=%d, output=%s", days, seed, output)
    logger.info("Simulation complete.")


if __name__ == "__main__":
    app()
