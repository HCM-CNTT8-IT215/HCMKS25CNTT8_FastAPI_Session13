from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

from model import MenuItem

def create_menu_item_service(db: Session, data):
    try:
        existed = db.query(MenuItem).filter(
            MenuItem.dish_code == data.dish_code
        ).first()

        if existed:
            raise HTTPException(
                status_code=400,
                detail="dish_code already exists"
            )

        item = MenuItem(**data.model_dump())

        db.add(item)
        db.commit()
        db.refresh(item)

        return item

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Duplicate dish_code"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Internal Server Error"
        )

def get_all_menu_item_service(db: Session):
    return db.query(MenuItem).all()

def get_one_menu_item_service(db: Session, item_id: int):
    return db.query(MenuItem).filter(
        MenuItem.id == item_id
    ).first()

def update_menu_item_service(db: Session, item_id: int, update_data):
    try:

        item = db.query(MenuItem).filter(
            MenuItem.id == item_id
        ).first()

        if not item:
            return None

        data = update_data.model_dump(exclude_unset=True)

        if "dish_code" in data:
            existed = db.query(MenuItem).filter(
                MenuItem.dish_code == data["dish_code"],
                MenuItem.id != item_id
            ).first()

            if existed:
                raise HTTPException(
                    status_code=400,
                    detail="dish_code already exists"
                )

        for key, value in data.items():
            setattr(item, key, value)

        db.commit()
        db.refresh(item)

        return item

    except:
        db.rollback()
        raise

def delete_menu_item_service(db: Session, item_id: int):
    try:
        item = db.query(MenuItem).filter(
            MenuItem.id == item_id
        ).first()

        if not item:
            return False

        db.delete(item)
        db.commit()

        return True

    except:
        db.rollback()
        raise