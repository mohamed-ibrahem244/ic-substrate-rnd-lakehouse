from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from simulator.schemas import LotStatus, LotType, MesLotEvent, RecipeTag


def test_valid_mes_lot_event() -> None:
    event = MesLotEvent(
        event_id="EVT-0001",
        lot_id="LOT-2026-0001.01",
        mother_lot_id="LOT-2026-0001",
        is_child_split=True,
        lot_type=LotType.DOE,
        doe_leg="LEG-01",
        product_code="PROD-A",
        recipe_tag=RecipeTag.NEW,
        build_up_layer="BU01",
        process_step="COPPER_PLATING",
        tool_id="Plater-01",
        panel_count=12,
        rework_count=0,
        status=LotStatus.COMPLETED,
        track_in_ts=datetime(2026, 12, 14, 8, 0, tzinfo=UTC),
        track_out_ts=datetime(2026, 12, 14, 9, 0, tzinfo=UTC),
    )
    assert event.lot_id == "LOT-2026-0001.01"
    assert event.panel_count == 12


def test_rejects_track_out_before_track_in() -> None:
    with pytest.raises(ValidationError, match="track_out_ts"):
        MesLotEvent(
            event_id="EVT-0002",
            lot_id="LOT-2026-0001",
            mother_lot_id="LOT-2026-0001",
            lot_type=LotType.LIVE,
            product_code="PROD-A",
            recipe_tag=RecipeTag.POR,
            build_up_layer="BU02",
            process_step="OVEN_CURE",
            tool_id="Oven-01",
            panel_count=24,
            track_in_ts=datetime(2026, 12, 14, 10, 0, tzinfo=UTC),
            track_out_ts=datetime(2026, 12, 14, 9, 0, tzinfo=UTC),
        )


def test_rejects_invalid_layer_or_panel_count() -> None:
    with pytest.raises(ValidationError):
        MesLotEvent(
            event_id="EVT-0003",
            lot_id="LOT-2026-0002",
            mother_lot_id="LOT-2026-0002",
            lot_type=LotType.LIVE,
            product_code="PROD-A",
            recipe_tag=RecipeTag.POR,
            build_up_layer="BU99",
            process_step="PRE_CLEAN",
            tool_id="PreClean-01",
            panel_count=30,
            track_in_ts=datetime(2026, 12, 14, 8, 0, tzinfo=UTC),
            track_out_ts=datetime(2026, 12, 14, 8, 30, tzinfo=UTC),
        )
