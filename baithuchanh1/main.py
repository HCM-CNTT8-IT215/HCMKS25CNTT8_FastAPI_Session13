from fastapi import FastAPI, Depends, Request
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy.orm import Session
from typing import Optional, Literal
from datetime import datetime

from database import get_db, engine
from model import Base
import menu_item_service

Base.metadata.create_all(bind=engine)

app = FastAPI()

def response(status_code, message, error, data, path):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

class MenuItemCreate(BaseModel):
    dish_code: str
    dish_name: str
    calorie_count: int = Field(gt=0)
    price: float = Field(gt=0)
    status: Literal["AVAILABLE", "OUT_OF_STOCK"] = "AVAILABLE"

    @field_validator("dish_name")
    @classmethod
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError("dish_name cannot be empty")
        return v

class MenuItemUpdate(BaseModel):
    dish_code: Optional[str] = None
    dish_name: Optional[str] = None
    calorie_count: Optional[int] = Field(default=None, gt=0)
    price: Optional[float] = Field(default=None, gt=0)
    status: Optional[Literal["AVAILABLE", "OUT_OF_STOCK"]] = None

    @field_validator("dish_name")
    @classmethod
    def validate_name(cls, v):
        if v is not None and not v.strip():
            raise ValueError("dish_name cannot be empty")
        return v

class MenuItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dish_code: str
    dish_name: str
    calorie_count: int
    price: float
    status: str

@app.post("/menu-items")
def create_menu_item(
        item: MenuItemCreate,
        request: Request,
        db: Session = Depends(get_db)
):

    new_item = menu_item_service.create_menu_item_service(db, item)

    return response(
        201,
        "Thêm món ăn thành công",
        None,
        MenuItemResponse.model_validate(new_item).model_dump(),
        request.url.path
    )

@app.get("/menu-items")
def get_all(request: Request, db: Session = Depends(get_db)):

    items = menu_item_service.get_all_menu_item_service(db)

    return response(
        200,
        "Lấy danh sách món ăn thành công",
        None,
        [MenuItemResponse.model_validate(i).model_dump() for i in items],
        request.url.path
    )

@app.get("/menu-items/{item_id}")
def get_one(item_id: int, request: Request, db: Session = Depends(get_db)):

    item = menu_item_service.get_one_menu_item_service(db, item_id)

    if not item:
        return response(
            404,
            "Menu item not found",
            "Not Found",
            None,
            request.url.path
        )

    return response(
        200,
        "Lấy thông tin món ăn thành công",
        None,
        MenuItemResponse.model_validate(item).model_dump(),
        request.url.path
    )

@app.put("/menu-items/{item_id}")
def update(item_id: int, update_data: MenuItemUpdate, request: Request, db: Session = Depends(get_db)):

    item = menu_item_service.update_menu_item_service(
        db,
        item_id,
        update_data
    )

    if not item:
        return response(
            404,
            "Menu item not found",
            "Not Found",
            None,
            request.url.path
        )

    return response(
        200,
        "Cập nhật món ăn thành công",
        None,
        MenuItemResponse.model_validate(item).model_dump(),
        request.url.path
    )

@app.delete("/menu-items/{item_id}")
def delete(item_id: int, request: Request, db: Session = Depends(get_db)):

    deleted = menu_item_service.delete_menu_item_service(db, item_id)

    if not deleted:
        return response(
            404,
            "Menu item not found",
            "Not Found",
            None,
            request.url.path
        )

    return response(
        200,
        "Xóa món ăn thành công",
        None,
        None,
        request.url.path
    )