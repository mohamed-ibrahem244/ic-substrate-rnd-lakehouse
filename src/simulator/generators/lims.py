"""Generator 3: Synthetic LIMS bath chemistry analysis (lims_bath_analysis)."""

import random
from datetime import UTC, date, datetime

from simulator.schemas import LimsBathSample

# Generic synthetic bath parameters: (name, unit, lsl, lcl, target, ucl, usl, drift_per_1000_ahl)
BATH_PARAMETERS = [
    ("Cu2+", "g/L", 55.0, 60.0, 65.0, 70.0, 75.0, -5.0),
    ("H2SO4", "g/L", 62.0, 65.0, 70.0, 75.0, 78.0, 4.0),
    ("Cl-", "mg/L", 50.0, 60.0, 70.0, 80.0, 90.0, -3.0),
    ("Accelerator", "ml/L", 1.5, 2.0, 2.5, 3.0, 3.5, -0.4),
    ("Suppressor", "ml/L", 6.0, 7.0, 8.0, 9.0, 10.0, 0.5),
    ("Leveller", "ml/L", 4.0, 5.0, 6.0, 7.0, 8.0, -0.6),
]


def generate_lims_samples_for_day(
    sim_date: date,
    bath_ah_per_l: float,
    rng: random.Random,
) -> list[LimsBathSample]:
    """Generate one daily lab chemistry sample per bath parameter at 14:00 UTC."""
    samples: list[LimsBathSample] = []
    sample_ts = datetime(sim_date.year, sim_date.month, sim_date.day, 14, 0, tzinfo=UTC)

    for idx, (name, unit, lsl, lcl, target, ucl, usl, drift_per_1000) in enumerate(
        BATH_PARAMETERS, start=1
    ):
        drift = (bath_ah_per_l / 1000.0) * drift_per_1000
        noise = rng.gauss(0.0, (ucl - target) * 0.25)
        measured_value = round(max(0.0, target + drift + noise), 3)

        samples.append(
            LimsBathSample(
                sample_id=f"LIMS-{sim_date.strftime('%Y%m%d')}-{idx:02d}",
                tool_id="Plater-01",
                parameter_name=name,
                unit=unit,
                measured_value=measured_value,
                lsl=lsl,
                lcl=lcl,
                target=target,
                ucl=ucl,
                usl=usl,
                bath_ah_per_l=round(bath_ah_per_l, 1),
                sample_ts=sample_ts,
            )
        )

    return samples
