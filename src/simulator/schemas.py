"""Pydantic data blueprints (schemas) for our 6 synthetic R&D fab sources."""

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field, model_validator


class LotType(StrEnum):
    """Allowed R&D and production lot categories in an IC substrate line."""

    DUMMY = "DUMMY"
    CCL_TEST = "CCL_TEST"
    DOE = "DOE"
    OPTI = "OPTI"
    ADVANCE = "ADVANCE"
    VALIDATION = "VALIDATION"
    LIVE = "LIVE"


class RecipeTag(StrEnum):
    """Process condition label: standard (POR), tweaked (POR+), or experimental (NEW)."""

    POR = "POR"
    POR_PLUS = "POR+"
    NEW = "NEW"


class LotStatus(StrEnum):
    """Outcome of a lot at a given process step."""

    COMPLETED = "COMPLETED"
    HOLD = "HOLD"
    REWORK = "REWORK"
    SCRAP = "SCRAP"


class MesLotEvent(BaseModel):
    """One track-in / track-out event in mes_lot_history."""

    event_id: str
    lot_id: str
    mother_lot_id: str
    is_child_split: bool = False
    merged_into_lot_id: str | None = None
    lot_type: LotType
    doe_leg: str | None = None
    product_code: str
    recipe_tag: RecipeTag
    build_up_layer: str = Field(pattern=r"^BU0[1-6]$")
    process_step: str
    tool_id: str
    panel_count: int = Field(ge=1, le=24)
    rework_count: int = Field(default=0, ge=0)
    status: LotStatus = LotStatus.COMPLETED
    hold_reason: str | None = None
    track_in_ts: datetime
    track_out_ts: datetime

    @model_validator(mode="after")
    def check_timestamps_and_hold(self) -> "MesLotEvent":
        """Ensure track-out is never before track-in and holds have a reason."""
        if self.track_out_ts < self.track_in_ts:
            raise ValueError("track_out_ts must be greater than or equal to track_in_ts")
        if self.status == LotStatus.HOLD and not self.hold_reason:
            raise ValueError("hold_reason is required when status is HOLD")
        return self
