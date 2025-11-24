from fastapi import APIRouter, HTTPException, Query

from db_connection import SessionDep
from services.products import get_products ,get_product_details,\
                            Product, ProductCreate, ProductDetail, FilterParams, ProductUpdate,\
                            create_product, update_product, delete_product
from services.auth_admin import current_admin_dep
from typing import Annotated


router = APIRouter(
    prefix="/products",
    tags=["products"]
    )

@router.get("/", response_model=list[Product])
def read_products(filter_params: Annotated[FilterParams, Query()], session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")
    products = get_products(filter_params, session, current_admin)
    return products

@router.get("/{product_id}", response_model=ProductDetail)
def read_product_details(product_id: int, session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")
    
    product = get_product_details(product_id, session)
    return product

@router.post("/", response_model=Product)
def create_product_route(product_data: ProductCreate, session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")
    
    product = create_product(product_data, current_admin, session)
    return product

@router.put("/{product_id}", response_model=Product)
def update_product_route(product_id: int, product_data: ProductUpdate, session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")
    
    product = update_product(product_id, product_data, session, current_admin)
    return product

@router.delete("/{product_id}")
def delete_product_route(product_id: int, session: SessionDep, current_admin: current_admin_dep):
    if not current_admin:
        raise HTTPException(401, detail="Not enough permissions")
    
    if  delete_product(product_id, session):
        return {"detail": "Product deleted successfully"}
    else:
        return {"detail": "Failed to delete product"}

