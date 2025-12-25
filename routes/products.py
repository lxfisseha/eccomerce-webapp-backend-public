from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from db_connection import SessionDep
from services.auth_admin import current_admin_dep, current_admin_or_user_dep
from services.products import (FilterParams, Product, ProductCreate,
                               ProductDetail, ProductUpdate, create_product,
                               delete_product, get_product_details,
                               get_products, update_product)

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=list[Product])
def read_products(
    filter_params: Annotated[FilterParams, Query()],
    session: SessionDep,
    current_admin_or_user: current_admin_or_user_dep,
):
    products = get_products(filter_params, session)
    return products


@router.get("/{product_id}", response_model=ProductDetail)
def read_product_details(
    product_id: int,
    session: SessionDep,
    current_admin_or_user: current_admin_or_user_dep,
):
    product = get_product_details(product_id, session)
    return product


@router.post("/", response_model=Product)
def create_product_route(
    product_data: ProductCreate, session: SessionDep, current_admin: current_admin_dep
):
    product = create_product(product_data, current_admin, session)
    return product


@router.put("/{product_id}", response_model=Product)
def update_product_route(
    product_id: int,
    product_data: ProductUpdate,
    session: SessionDep,
    current_admin: current_admin_dep,
):
    product = update_product(product_id, product_data, session)
    return product


@router.delete("/{product_id}")
def delete_product_route(
    product_id: int, session: SessionDep, current_admin: current_admin_dep
):
    if delete_product(product_id, session):
        return {"detail": "Product deleted successfully"}
    else:
        return {"detail": "Failed to delete product"}
