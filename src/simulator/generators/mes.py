"""Generator 1: Synthetic MES lot history (mes_lot_history)."""

import csv
import random
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from simulator.schemas import LotStatus, LotType, MesLotEvent, RecipeTag

# Generic synthetic constants (never real employer names or recipes)
PRODUCTS = ["PROD-A", "PROD-B", "PROD-C"]
LAYERS = ["BU01", "BU02", "BU03", "BU04", "BU05", "BU06"]
PROCESS_STEPS = [
    ("PRE_CLEAN", "PreClean-01"),
    ("DRY_FILM_LAM", "Laminator-01"),
    ("EXPOSURE", "Exposure-01"),
    ("PLASMA", "Plasma-01"),
    ("COPPER_PLATING", "Plater-01"),
    ("OVEN_CURE", "Oven-01"),
    ("AOI_INSPECT", "AOI-01"),
]
HOLD_REASONS = ["Q_TIME_CHECK", "RECIPE_VERIFY", "METROLOGY_REVIEW"]


def generate_mes_events_for_day(
    sim_date: date,
    day_index: int,
    rng: random.Random,
    lots_per_day: int = 8,
) -> list[MesLotEvent]:
    """Generate synthetic MES track-in/track-out events for one day."""
    events: list[MesLotEvent] = []
    event_counter = 1

    for lot_num in range(1, lots_per_day + 1):
        mother_lot_id = f"LOT-{sim_date.year}-{day_index:02d}{lot_num:02d}"
        lot_type = rng.choice(list(LotType))
        product_code = rng.choice(PRODUCTS)
        layer = rng.choice(LAYERS)

        # Task 1: Recipe tag & DOE leg depend on lot type
        if lot_type == LotType.LIVE:
            recipe_tag = RecipeTag.POR
            doe_leg: str | None = None
        elif lot_type == LotType.DOE:
            recipe_tag = rng.choice(list(RecipeTag))
            doe_leg = f"LEG-{rng.randint(1, 5):02d}"
        else:
            recipe_tag = rng.choice([RecipeTag.POR, RecipeTag.POR_PLUS])
            doe_leg = None

        # Task 2: Child split (.01) for 40% of DOE and VALIDATION lots
        if lot_type in (LotType.DOE, LotType.VALIDATION) and rng.random() < 0.4:
            is_child_split = True
            lot_id = f"{mother_lot_id}.01"
            panel_count = rng.randint(4, 10)
        else:
            is_child_split = False
            lot_id = mother_lot_id
            panel_count = rng.randint(12, 24)

        # Walk the lot through 3 consecutive process steps on this day
        current_time = datetime(
            sim_date.year, sim_date.month, sim_date.day, rng.randint(6, 16), 0, tzinfo=UTC
        )
        start_step = rng.randint(0, len(PROCESS_STEPS) - 3)

        for process_step, tool_id in PROCESS_STEPS[start_step : start_step + 3]:
            track_in_ts = current_time

            # Task 3: Step duration, HOLD (8%), REWORK (10%), or COMPLETED (82%)
            duration = timedelta(minutes=rng.randint(25, 90))
            track_out_ts = track_in_ts + duration

            roll = rng.random()
            if roll < 0.08:
                status = LotStatus.HOLD
                hold_reason: str | None = rng.choice(HOLD_REASONS)
                rework_count = 0
            elif roll < 0.18:
                status = LotStatus.REWORK
                hold_reason = None
                rework_count = rng.randint(1, 3)
            else:
                status = LotStatus.COMPLETED
                hold_reason = None
                rework_count = 0

            events.append(
                MesLotEvent(
                    event_id=f"EVT-{sim_date.strftime('%Y%m%d')}-{event_counter:04d}",
                    lot_id=lot_id,
                    mother_lot_id=mother_lot_id,
                    is_child_split=is_child_split,
                    lot_type=lot_type,
                    doe_leg=doe_leg,
                    product_code=product_code,
                    recipe_tag=recipe_tag,
                    build_up_layer=layer,
                    process_step=process_step,
                    tool_id=tool_id,
                    panel_count=panel_count,
                    rework_count=rework_count,
                    status=status,
                    hold_reason=hold_reason,
                    track_in_ts=track_in_ts,
                    track_out_ts=track_out_ts,
                )
            )
            event_counter += 1
            current_time = track_out_ts + timedelta(minutes=rng.randint(15, 60))

    return events


def write_mes_csv(events: list[MesLotEvent], output_path: Path) -> None:
    """Write a list of validated MesLotEvent rows to a CSV file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(MesLotEvent.model_fields.keys())
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for event in events:
            writer.writerow(event.model_dump(mode="json"))
