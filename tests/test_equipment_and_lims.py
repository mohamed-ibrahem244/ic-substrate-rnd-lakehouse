import random
from datetime import date

from simulator.generators.equipment import (
    generate_oven_logs_for_day,
    generate_plater_logs_for_day,
)
from simulator.generators.lims import generate_lims_samples_for_day
from simulator.generators.mes import generate_mes_events_for_day


def test_plater_logs_link_to_mes_and_include_alarms() -> None:
    rng = random.Random(42)
    day = date(2026, 12, 14)
    mes_events = generate_mes_events_for_day(day, day_index=1, rng=rng, lots_per_day=80)
    plater_logs = generate_plater_logs_for_day(day, mes_events, bath_ah_per_l=250.0, rng=rng)

    plating_lot_ids = {e.lot_id for e in mes_events if e.process_step == "COPPER_PLATING"}
    assert len(plater_logs) > 0
    assert {log.lot_id for log in plater_logs} == plating_lot_ids
    assert any(log.alarm_code is not None for log in plater_logs)
    assert len({log.current_amps for log in plater_logs}) > 1


def test_oven_logs_stay_mostly_in_window_with_occasional_spikes() -> None:
    rng = random.Random(99)
    day = date(2026, 12, 14)
    mes_events = generate_mes_events_for_day(day, day_index=1, rng=rng, lots_per_day=120)
    oven_logs = generate_oven_logs_for_day(day, mes_events, rng=rng)

    assert len(oven_logs) > 0
    in_window = [log for log in oven_logs if abs(log.actual_dwell_temp_c - log.target_temp_c) <= 3]
    out_of_window = [
        log for log in oven_logs if abs(log.actual_dwell_temp_c - log.target_temp_c) > 3
    ]
    assert len(in_window) > len(out_of_window)
    assert len(out_of_window) > 0


def test_lims_chemistry_drifts_as_bath_age_climbs() -> None:
    fresh_bath = generate_lims_samples_for_day(
        date(2026, 12, 1), bath_ah_per_l=50.0, rng=random.Random(42)
    )
    aged_bath = generate_lims_samples_for_day(
        date(2026, 12, 30), bath_ah_per_l=1200.0, rng=random.Random(42)
    )

    assert len(fresh_bath) == 6
    cu_fresh = next(s for s in fresh_bath if s.parameter_name == "Cu2+")
    cu_aged = next(s for s in aged_bath if s.parameter_name == "Cu2+")
    assert cu_aged.measured_value < cu_fresh.measured_value
