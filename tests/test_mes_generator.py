import random
from datetime import date
from pathlib import Path

from simulator.generators.mes import generate_mes_events_for_day, write_mes_csv
from simulator.schemas import LotStatus, LotType, RecipeTag


def test_same_seed_produces_identical_mes_events() -> None:
    day = date(2026, 12, 14)
    run_1 = generate_mes_events_for_day(day, day_index=1, rng=random.Random(42))
    run_2 = generate_mes_events_for_day(day, day_index=1, rng=random.Random(42))
    assert run_1 == run_2
    assert len(run_1) == 24  # 8 lots * 3 steps


def test_live_lots_always_use_por_and_doe_lots_have_legs() -> None:
    rng = random.Random(42)
    events = generate_mes_events_for_day(date(2026, 12, 14), day_index=1, rng=rng, lots_per_day=60)

    live_events = [e for e in events if e.lot_type == LotType.LIVE]
    doe_events = [e for e in events if e.lot_type == LotType.DOE]

    assert len(live_events) > 0
    assert len(doe_events) > 0
    assert all(e.recipe_tag == RecipeTag.POR and e.doe_leg is None for e in live_events)
    assert all(e.doe_leg is not None and e.doe_leg.startswith("LEG-") for e in doe_events)


def test_splits_holds_and_reworks_appear_and_csv_writes(tmp_path: Path) -> None:
    rng = random.Random(7)
    events = generate_mes_events_for_day(date(2026, 12, 14), day_index=1, rng=rng, lots_per_day=80)

    assert any(e.is_child_split and e.lot_id.endswith(".01") for e in events)
    assert any(e.status == LotStatus.HOLD and e.hold_reason is not None for e in events)
    assert any(e.status == LotStatus.REWORK and e.rework_count >= 1 for e in events)

    csv_path = tmp_path / "mes_lot_history.csv"
    write_mes_csv(events, csv_path)
    lines = csv_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == len(events) + 1  # header + rows
