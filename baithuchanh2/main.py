from enum import Enum
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field, ConfigDict

from database import engine, Base, get_db
from boarding_slot_service import *

Base.metadata.create_all(bind=engine)

app = FastAPI()


class RoomSize(str, Enum):
    SMALL = "SMALL"
    MEDIUM = "MEDIUM"
    LARGE = "LARGE"


class SlotStatus(str, Enum):
    VACANT = "VACANT"
    OCCUPIED = "OCCUPIED"


class BoardingSlotCreate(BaseModel):
    slot_number: str = Field(..., min_length=1)
    room_size: RoomSize
    price_per_day: float = Field(..., gt=0)
    status: SlotStatus = SlotStatus.VACANT


class BoardingSlotUpdate(BaseModel):
    slot_number: Optional[str] = None
    room_size: Optional[RoomSize] = None
    price_per_day: Optional[float] = Field(default=None, gt=0)
    status: Optional[SlotStatus] = None


@app.post("/boarding-slots")
def create(
        slot: BoardingSlotCreate,
        request: Request,
        db: Session = Depends(get_db)
):
    return create_slot(db, slot, request)


@app.get("/boarding-slots")
def get_all(
        request: Request,
        db: Session = Depends(get_db)
):
    return get_all_slots(db, request)


@app.get("/boarding-slots/{slot_id}")
def get_one(
        slot_id: int,
        request: Request,
        db: Session = Depends(get_db)
):
    return get_slot(slot_id, db, request)


@app.put("/boarding-slots/{slot_id}")
def update(
        slot_id: int,
        slot: BoardingSlotUpdate,
        request: Request,
        db: Session = Depends(get_db)
):
    return update_slot(slot_id, slot, db, request)


@app.delete("/boarding-slots/{slot_id}")
def delete(
        slot_id: int,
        request: Request,
        db: Session = Depends(get_db)
):
    return delete_slot(slot_id, db, request)