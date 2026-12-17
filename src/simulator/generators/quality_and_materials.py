"""Generators 4, 5 & 6: Metrology 36-pt Cu, AOI Defects, and Dry Film Storage Log."""

import random
from datetime import UTC, date, datetime, timedelta

from simulator.schemas import (
    AoiDefectEvent,
    DryFilmStorageLog,
    MesLotEvent,
    Metrology36PtCu,
    PlaterCellLog,
)

DEFECT_CODES = ["CU_RESIDUE", "CU_OPEN", "CU_SHORT", "CU_VOID", "THICK_OOS"]
FILM_TYPES = ["DF-TYPE-A", "DF-TYPE-B", "DF-TYPE-C"]
FROZEN_COPY_PASTE_THAW = datetime(2026, 12, 5, 13, 55, tzinfo=UTC)


def generate_metrology_36pt_for_day(
    sim_date: date,
    mes_events: list[MesLotEvent],
    rng: random.Random,
) -> list[Metrology36PtCu]:
    """Generate 36-point Cu thickness scans for buy-off / plated lots."""
    rows: list[Metrology36PtCu] = []
    plated_events = [e for e in mes_events if e.process_step == "COPPER_PLATING"]
    counter = 1

    for event in plated_events[:3]:  # Scan up to 3 buy-off panels per day
        panel_id = f"{event.lot_id}-P01"

        if rng.random() < 0.10:
            spec_lsl_um, spec_usl_um = 0.72, 0.90
        else:
            spec_lsl_um, spec_usl_um = 17.0, 21.0

        for point_idx in range(1, 37):
            zone = "EDGE" if point_idx <= 16 else "CENTER"
            # Edges plate ~0.6 um thicker than the center of the panel
            base = 19.4 if zone == "EDGE" else 18.8
            thickness_um = round(rng.gauss(base, 0.25), 3)

            rows.append(
                Metrology36PtCu(
                    measurement_id=f"MET-{sim_date.strftime('%Y%m%d')}-{counter:04d}",
                    lot_id=event.lot_id,
                    panel_id=panel_id,
                    point_idx=point_idx,
                    zone=zone,
                    thickness_um=thickness_um,
                    spec_lsl_um=spec_lsl_um,
                    spec_usl_um=spec_usl_um,
                    measured_ts=event.track_out_ts + timedelta(minutes=15),
                )
            )
            counter += 1

    return rows


def generate_aoi_defects_for_day(
    sim_date: date,
    mes_events: list[MesLotEvent],
    plater_logs: list[PlaterCellLog],
    rng: random.Random,
) -> list[AoiDefectEvent]:
    """Generate AOI defect coordinates; RFID-07 and LEG-03 have 3x higher defect counts."""
    defects: list[AoiDefectEvent] = []
    rfid_by_lot = {log.lot_id: log.holder_rfid for log in plater_logs}
    counter = 1

    for event in mes_events:
        if event.process_step != "AOI_INSPECT":
            continue

        holder_rfid = rfid_by_lot.get(event.lot_id)

        if holder_rfid == "RFID-07" or event.doe_leg == "LEG-03":
            defect_count = rng.randint(6, 10)  # 3x higher!
        else:
            defect_count = rng.randint(1, 3)

        for _ in range(defect_count):
            panel_num = rng.randint(1, event.panel_count)
            defects.append(
                AoiDefectEvent(
                    defect_id=f"AOI-{sim_date.strftime('%Y%m%d')}-{counter:04d}",
                    lot_id=event.lot_id,
                    panel_id=f"{event.lot_id}-P{panel_num:02d}",
                    defect_code=rng.choice(DEFECT_CODES),
                    x_mm=round(rng.uniform(0.0, 515.0), 2),
                    y_mm=round(rng.uniform(0.0, 510.0), 2),
                    inspected_ts=event.track_out_ts,
                )
            )
            counter += 1

    return defects


def generate_dry_film_logs_for_day(
    sim_date: date,
    day_index: int,
    rng: random.Random,
    rolls_per_day: int = 6,
) -> list[DryFilmStorageLog]:
    """Generate manual dry-film storage entries with copy-paste & unit-typo bugs."""
    logs: list[DryFilmStorageLog] = []

    for idx in range(1, rolls_per_day + 1):
        used_ts = datetime(
            sim_date.year, sim_date.month, sim_date.day, rng.randint(7, 20), 0, tzinfo=UTC
        )

        if day_index == 5:
            thaw_ts = FROZEN_COPY_PASTE_THAW
        elif rng.random() < 0.08:
            thaw_ts = used_ts - timedelta(days=rng.randint(8, 12))
        else:
            thaw_ts = used_ts - timedelta(days=rng.randint(1, 5))

        if rng.random() < 0.10:
            film_thickness, unit = 25000.0, "nm"
        else:
            film_thickness, unit = 25.0, "um"

        logs.append(
            DryFilmStorageLog(
                roll_id=f"DF-{sim_date.strftime('%Y%m%d')}-{idx:02d}",
                film_type=rng.choice(FILM_TYPES),
                thaw_ts=thaw_ts,
                used_ts=used_ts,
                film_thickness=film_thickness,
                unit=unit,
            )
        )

    return logs
