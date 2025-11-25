from fastapi import APIRouter, Depends, HTTPException, UploadFile, Form

from services import shop as shop_services
from db_connection import SessionDep
from schemas import shop as shop_schemas
from services.auth_admin import current_admin_dep

from typing import Annotated


router = APIRouter(tags=["shop"])


@router.get("/shop/{shop_id}")
def read_shop(session: SessionDep, shop_id: int):
    shop = shop_services.get_shop_info(shop_id, session)
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")
    return shop

@router.post("/shop/")
def create_shop(session: SessionDep, shop_data: Annotated[shop_schemas.ShopCreate, Form()], current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(status_code=400, detail="Not enough permission")
    shop = shop_services.setup_shop(shop_data, session)
    return shop
    # return shop_data.shop_logo.size

@router.put("/shop/{shop_id}")
def update_shop(shop_id: int, shop_data: Annotated[shop_services.ShopUpdate, Form()], session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(status_code=400, detail="Not enough permission")
    shop = shop_services.update_shop_info(shop_id,  shop_data, session)
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")
    return shop

@router.delete("/shop/{shop_id}")
def delete_shop(shop_id: int, session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(status_code=400, detail="Not enough permission")
    shop = shop_services.get_shop_info(shop_id, session)
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")
    shop_services.remove_shop_info(shop_id, session)
    return {"detail": "Shop deleted successfully"}
