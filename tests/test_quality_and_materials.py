import random
from datetime import date

from simulator.generators.equipment import generate_plater_logs_for_day
from simulator.generators.mes import generate_mes_events_for_day
from simulator.generators.quality_and_materials import (
    FROZEN_COPY_PASTE_THAW,
    generate_aoi_defects_for_day,
    generate_dry_film_logs_for_day,
    generate_metrology_36pt_for_day,
)


def test_metrology_generates_36_points_and_occasional_wrong_spec() -> None:
    rng = random.Random(42)
    all_rows = []
    for day_idx in range(1, 25):
        day = date(2026, 12, day_idx)
        mes = generate_mes_events_for_day(day, day_index=day_idx, rng=rng)
        all_rows.extend(generate_metrology_36pt_for_day(day, mes, rng=rng))

    assert len(all_rows) > 0
    assert len(all_rows) % 36 == 0
    assert any(r.spec_usl_um == 0.90 for r in all_rows)
    assert any(r.spec_usl_um == 21.0 for r in all_rows)


def test_aoi_defects_spike_on_rfid_07_or_leg_03() -> None:
    rng = random.Random(12)
    day = date(2026, 12, 14)
    mes = generate_mes_events_for_day(day, day_index=1, rng=rng, lots_per_day=120)
    plater = generate_plater_logs_for_day(day, mes, bath_ah_per_l=200.0, rng=rng)
    defects = generate_aoi_defects_for_day(day, mes, plater, rng=rng)

    assert len(defects) > 0
    counts_by_lot: dict[str, int] = {}
    for d in defects:
        counts_by_lot[d.lot_id] = counts_by_lot.get(d.lot_id, 0) + 1

    assert max(counts_by_lot.values()) >= 6
    assert min(counts_by_lot.values()) <= 3


def test_dry_film_logs_contain_copy_paste_and_unit_typo_bugs() -> None:
    rng = random.Random(42)
    day5_logs = generate_dry_film_logs_for_day(
        date(2026, 12, 5), day_index=5, rng=rng, rolls_per_day=6
    )
    assert all(log.thaw_ts == FROZEN_COPY_PASTE_THAW for log in day5_logs)

    many_logs = generate_dry_film_logs_for_day(
        date(2026, 12, 10), day_index=10, rng=rng, rolls_per_day=80
    )
    assert any(log.unit == "nm" and log.film_thickness == 25000.0 for log in many_logs)
    assert any((log.used_ts - log.thaw_ts).days > 7 for log in many_logs)
