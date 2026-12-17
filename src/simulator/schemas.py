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


class PlaterCellLog(BaseModel):
    """One electroplating cell reading linked to an MES lot event."""

    log_id: str
    lot_id: str
    tool_id: str = "Plater-01"
    cell_id: str
    holder_rfid: str
    current_amps: float = Field(gt=0)
    voltage_volts: float = Field(gt=0)
    bath_ah_per_l: float = Field(ge=0)
    alarm_code: str | None = None
    event_ts: datetime


class OvenProfileLog(BaseModel):
    """One curing oven chamber run linked to an MES lot event."""

    log_id: str
    lot_id: str
    tool_id: str = "Oven-01"
    chamber_id: str
    target_temp_c: float = Field(gt=0)
    actual_dwell_temp_c: float = Field(gt=0)
    dwell_minutes: int = Field(ge=1)
    event_ts: datetime


class LimsBathSample(BaseModel):
    """One daily lab chemistry measurement with spec & control limits."""

    sample_id: str
    tool_id: str = "Plater-01"
    parameter_name: str
    unit: str
    measured_value: float = Field(ge=0)
    lsl: float
    lcl: float
    target: float
    ucl: float
    usl: float
    bath_ah_per_l: float = Field(ge=0)
    sample_ts: datetime

    @model_validator(mode="after")
    def check_limit_order(self) -> "LimsBathSample":
        """Spec and control limits must be ordered: LSL <= LCL <= target <= UCL <= USL."""
        if not (self.lsl <= self.lcl <= self.target <= self.ucl <= self.usl):
            raise ValueError("Limits must satisfy lsl <= lcl <= target <= ucl <= usl")
        return self


class Metrology36PtCu(BaseModel):
    """One thickness point from a 36-point copper metrology scan."""

    measurement_id: str
    lot_id: str
    panel_id: str
    tool_id: str = "Metrology-01"
    point_idx: int = Field(ge=1, le=36)
    zone: str = Field(pattern=r"^(CENTER|EDGE)$")
    thickness_um: float = Field(gt=0)
    spec_lsl_um: float = Field(gt=0)
    spec_usl_um: float = Field(gt=0)
    measured_ts: datetime


class AoiDefectEvent(BaseModel):
    """One optical inspection defect coordinate on a 515 x 510 mm panel."""

    defect_id: str
    lot_id: str
    panel_id: str
    tool_id: str = "AOI-01"
    defect_code: str
    x_mm: float = Field(ge=0.0, le=515.0)
    y_mm: float = Field(ge=0.0, le=510.0)
    inspected_ts: datetime


class DryFilmStorageLog(BaseModel):
    """One manual dry-film roll thaw & usage entry (allows unit typos for DQ testing)."""

    roll_id: str
    film_type: str
    thaw_ts: datetime
    used_ts: datetime
    film_thickness: float = Field(gt=0)
    unit: str = Field(pattern=r"^(um|nm)$")
