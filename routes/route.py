from fastapi import APIRouter, Depends,HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
from app.App import App
from sqlalchemy.orm import Session
from datetime import date, datetime
from config.constants import Constants
from sqlalchemy import text
from util.helper.helper import serialize_row

from enum import Enum

class RoleEnum(str, Enum):
    data_engineer = "Data Engineer"
    data_analyst = "Data Analyst"
    ai_engineer = "AI Engineer"


router = APIRouter(prefix="/api/v1", tags=["Interview Scheduling"])

class ScheduleRequest(BaseModel):
    name:             str
    role:             RoleEnum
    experience_years: int
    preferred_time:   datetime          # e.g. "2025-04-15 10:00:00"
    source:           str = "vapi_voice_agent"

class ScheduleResponse(BaseModel):
    status:         str
    message:        str
    scheduled_time: Optional[date] = None
    interviewer:    Optional[str] = None


@router.post(
    "/schedule-interview",
    response_model=ScheduleResponse,
    summary="Schedule a new interview for a candidate"
)
async def schedule_interview(
    request: ScheduleRequest,
    db: Session = Depends(App.get_db)
):
    # Validate preferred_time format

    try:
        result = db.execute(
            text(Constants.Database.SCHEDULE_INTERVIEW),
            {
                "name":             request.name,
                "role":             request.role,
                "experience_years": request.experience_years,
                "preferred_time":   request.preferred_time,
                "source":           request.source,
            }
        )
 
        row = result.fetchone()
        App.logger.info(__name__, f"schedule_interview executed stored procedure result: {row}")
 
        if not row:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="No response returned from stored procedure."
            )
 
        data = dict(row._mapping)
        App.logger.debug(__name__, f"schedule_interview serialized data: {data}")

        db.commit()
 
        if data.get("status") == "error":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=data.get("message", "Scheduling failed.")
            )
        
        response = ScheduleResponse(**data)

        
        db.commit()

        return response
 
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        App.logger.error(__name__, f"schedule_interview error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )
    



# ─────────────────────────────────────────────
# Cancel / Update Interview
# ─────────────────────────────────────────────
class ActionEnum(str, Enum):
    cancel = "cancel"
    update = "update"

class CancelUpdateRequest(BaseModel):
    name:     str
    action:   ActionEnum
    new_time: Optional[datetime] = None   # Required only when action = "update"


class CancelUpdateResponse(BaseModel):
    status:  str
    message: str


@router.post(
    "/cancel-update-interview",
    response_model=CancelUpdateResponse,
    summary="Cancel or reschedule an existing interview"
)
async def cancel_update_interview(
    request: CancelUpdateRequest,
    db: Session = Depends(App.get_db)
):
    # Guard: new_time is mandatory for "update" action
    if request.action == ActionEnum.update and request.new_time is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="new_time is required when action is 'update'."
        )

    try:
        result = db.execute(
            text(Constants.Database.CANCEL_UPDATE_INTERVIEW),
            {
                "name":     request.name,
                "action":   request.action,
                "new_time": request.new_time,
            }
        )

        # What if the record is not available for the given name?

        row = result.fetchone()
        App.logger.info(__name__, f"cancel_update_interview SP result: {row}")

        if not row:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="No response returned from stored procedure."
            )

        data = dict(row._mapping)
        App.logger.debug(__name__, f"cancel_update_interview serialized data: {data}")

        db.commit()

        if data.get("status") == "error":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=data.get("message", "Cancel/update operation failed.")
            )

        return CancelUpdateResponse(**data)

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        App.logger.error(__name__, f"cancel_update_interview error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )
    

# ─────────────────────────────────────────────
# Check Availability
# ─────────────────────────────────────────────

class AvailabilitySlot(BaseModel):
    interviewer:       str
    available_slot:    datetime
    role:              Optional[str] = None


class CheckAvailabilityRequest(BaseModel):
    role: RoleEnum


class CheckAvailabilityResponse(BaseModel):
    status: str
    slots:  List[AvailabilitySlot] = []


@router.post(
    "/check-availability",
    response_model=CheckAvailabilityResponse,
    summary="Check available interview slots for a given role"
)
async def check_availability(
    request: CheckAvailabilityRequest,
    db: Session = Depends(App.get_db)
):
    
    App.logger.info(__name__, f"Received check_availability request for role: {request.role}")
    try:
        result = db.execute(
            text(Constants.Database.CHECK_AVAILABILITY),
            {
                "role": request.role,
            }
        )

        rows = result.fetchall()
        App.logger.info(__name__, f"check_availability SP returned {len(rows)} row(s)")

        if len(rows) == 1:
            data = dict(rows[0]._mapping)
            if data.get("status") == "error":
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=data.get("message", "No available slots found.")
                )

        if not rows:
            # Not an error — just no slots found; return empty list gracefully
            return CheckAvailabilityResponse(status="success", slots=[])

        # First row carries the status/error signal (mirrors SP convention)
        first = dict(rows[0]._mapping)
        App.logger.debug(__name__, f"check_availability first row: {first}")

        if first.get("status") == "error":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=first.get("message", "Availability check failed.")
            )

        slots = [AvailabilitySlot(**dict(row._mapping)) for row in rows]

        return CheckAvailabilityResponse(status="success", slots=slots)

    except HTTPException:
        raise
    except Exception as e:
        App.logger.error(__name__, f"check_availability error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )