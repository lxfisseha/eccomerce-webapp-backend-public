from fastapi import APIRouter, Depends, HTTPException, UploadFile
from schemas import shop as shop_schemas
from services import shop as shop_services
from db_connection import SessionDep

router = APIRouter()


@router.get("/shop/{shop_id}")
def read_shop(session: SessionDep, shop_id: int):
    shop = shop_services.get_shop_info(shop_id, session)
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")
    return shop

@router.post("/shop/")
def create_shop(session: SessionDep, shop_data: shop_schemas.shop_form, shop_logo: UploadFile):
    shop = shop_services.setup_shop(shop_data, shop_logo, session)
    return shop

@router.put("/shop/{shop_id}")
def update_shop(shop_id: int, shop_data: shop_schemas.shop_update_form, session: SessionDep, shop_logo: UploadFile| None = None):
    shop = shop_services.update_shop_info(shop_id,  shop_data, session, shop_logo=shop_logo)
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")
    return shop

@router.delete("/shop/{shop_id}")
def delete_shop(shop_id: int, session: SessionDep):
    shop = shop_services.get_shop_info(shop_id, session)
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")
    shop_services.remove_shop_info(shop_id, session)
    return {"detail": "Shop deleted successfully"}
