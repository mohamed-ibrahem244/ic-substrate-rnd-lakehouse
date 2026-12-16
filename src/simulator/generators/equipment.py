"""Generator 2: Synthetic equipment logs (eq_plater_cells and eq_oven_profiles)."""

import random
from datetime import date

from simulator.schemas import MesLotEvent, OvenProfileLog, PlaterCellLog

PLATER_CELLS = [f"CELL-{i:02d}" for i in range(1, 11)]
HOLDER_RFIDS = [f"RFID-{i:02d}" for i in range(1, 13)]
PLATER_ALARMS = ["TRANSPORTER_ERR", "RECTIFIER_WARN", "LEVEL_LOW"]
OVEN_CHAMBERS = ["CH-01", "CH-02"]
OVEN_TARGETS_C = [170.0, 180.0]


def generate_plater_logs_for_day(
    sim_date: date,
    mes_events: list[MesLotEvent],
    bath_ah_per_l: float,
    rng: random.Random,
) -> list[PlaterCellLog]:
    """Generate plating cell logs for every COPPER_PLATING step in today's MES events."""
    logs: list[PlaterCellLog] = []
    counter = 1

    for event in mes_events:
        if event.process_step != "COPPER_PLATING":
            continue

        cell_id = rng.choice(PLATER_CELLS)
        holder_rfid = rng.choice(HOLDER_RFIDS)

        current_amps = round(rng.uniform(18.0, 26.0), 2)
        voltage_volts = round(rng.uniform(3.5, 4.5), 2)
        if rng.random() < 0.10:
            alarm_code: str | None = rng.choice(PLATER_ALARMS)
        else:
            alarm_code = None

        logs.append(
            PlaterCellLog(
                log_id=f"PLT-{sim_date.strftime('%Y%m%d')}-{counter:04d}",
                lot_id=event.lot_id,
                tool_id=event.tool_id,
                cell_id=cell_id,
                holder_rfid=holder_rfid,
                current_amps=current_amps,
                voltage_volts=voltage_volts,
                bath_ah_per_l=round(bath_ah_per_l, 1),
                alarm_code=alarm_code,
                event_ts=event.track_in_ts,
            )
        )
        counter += 1

    return logs


def generate_oven_logs_for_day(
    sim_date: date,
    mes_events: list[MesLotEvent],
    rng: random.Random,
) -> list[OvenProfileLog]:
    """Generate curing oven chamber logs for every OVEN_CURE step in today's MES events."""
    logs: list[OvenProfileLog] = []
    counter = 1

    for event in mes_events:
        if event.process_step != "OVEN_CURE":
            continue

        chamber_id = rng.choice(OVEN_CHAMBERS)
        target_temp_c = rng.choice(OVEN_TARGETS_C)
        dwell_minutes = rng.choice([30, 60, 110])

        if rng.random() < 0.08:
            offset = rng.choice([-5.5, 5.5])
        else:
            offset = rng.uniform(-2.5, 2.5)
        actual_dwell_temp_c = round(target_temp_c + offset, 2)

        logs.append(
            OvenProfileLog(
                log_id=f"OVN-{sim_date.strftime('%Y%m%d')}-{counter:04d}",
                lot_id=event.lot_id,
                tool_id=event.tool_id,
                chamber_id=chamber_id,
                target_temp_c=target_temp_c,
                actual_dwell_temp_c=actual_dwell_temp_c,
                dwell_minutes=dwell_minutes,
                event_ts=event.track_in_ts,
            )
        )
        counter += 1

    return logs
