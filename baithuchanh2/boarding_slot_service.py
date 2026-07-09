from fastapi import HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime

from model import BoardingSlot


def response(status_code, message, error, data, path):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


def create_slot(db: Session, slot, request: Request):

    existed = db.query(BoardingSlot).filter(
        BoardingSlot.slot_number == slot.slot_number
    ).first()

    if existed:
        raise HTTPException(
            status_code=400,
            detail=response(
                400,
                "Slot number already exists",
                "Bad Request",
                None,
                request.url.path
            )
        )

    new_slot = BoardingSlot(**slot.model_dump())

    try:
        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)

        return response(
            201,
            "Create successfully",
            None,
            {
                "id": new_slot.id,
                "slot_number": new_slot.slot_number,
                "room_size": new_slot.room_size,
                "price_per_day": new_slot.price_per_day,
                "status": new_slot.status
            },
            request.url.path
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=response(
                500,
                "Database Error",
                "Internal Server Error",
                None,
                request.url.path
            )
        )


def get_all_slots(db: Session, request: Request):

    slots = db.query(BoardingSlot).all()

    data = []

    for item in slots:
        data.append({
            "id": item.id,
            "slot_number": item.slot_number,
            "room_size": item.room_size,
            "price_per_day": item.price_per_day,
            "status": item.status
        })

    return response(
        200,
        "Lấy danh sách thành công",
        None,
        data,
        request.url.path
    )


def get_slot(slot_id, db: Session, request: Request):

    slot = db.query(BoardingSlot).filter(
        BoardingSlot.id == slot_id
    ).first()

    if not slot:
        raise HTTPException(
            status_code=404,
            detail=response(
                404,
                "Boarding Slot not found",
                "Not Found",
                None,
                request.url.path
            )
        )

    return response(
        200,
        "Lấy dữ liệu thành công",
        None,
        {
            "id": slot.id,
            "slot_number": slot.slot_number,
            "room_size": slot.room_size,
            "price_per_day": slot.price_per_day,
            "status": slot.status
        },
        request.url.path
    )


def update_slot(slot_id, slot_update, db: Session, request: Request):

    slot = db.query(BoardingSlot).filter(
        BoardingSlot.id == slot_id
    ).first()

    if not slot:
        raise HTTPException(
            status_code=404,
            detail=response(
                404,
                "Boarding Slot not found",
                "Not Found",
                None,
                request.url.path
            )
        )

    data = slot_update.model_dump(exclude_unset=True)

    for key, value in data.items():
        setattr(slot, key, value)

    try:
        db.commit()
        db.refresh(slot)

        return response(
            200,
            "Update successfully",
            None,
            {
                "id": slot.id,
                "slot_number": slot.slot_number,
                "room_size": slot.room_size,
                "price_per_day": slot.price_per_day,
                "status": slot.status
            },
            request.url.path
        )

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=response(
                400,
                "Slot number already exists",
                "Bad Request",
                None,
                request.url.path
            )
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=response(
                500,
                "Database Error",
                "Internal Server Error",
                None,
                request.url.path
            )
        )


def delete_slot(slot_id, db: Session, request: Request):

    slot = db.query(BoardingSlot).filter(
        BoardingSlot.id == slot_id
    ).first()

    if not slot:
        raise HTTPException(
            status_code=404,
            detail=response(
                404,
                "Boarding Slot not found",
                "Not Found",
                None,
                request.url.path
            )
        )

    try:
        db.delete(slot)
        db.commit()

        return response(
            200,
            "Delete successfully",
            None,
            None,
            request.url.path
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=response(
                500,
                "Database Error",
                "Internal Server Error",
                None,
                request.url.path
            )
        )